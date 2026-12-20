"""Model training / loading.

The dashboard never trains a model while you click around:
  * `python train_models.py` trains once and saves models/model_bundle.joblib,
  * the app loads that file and caches it in memory with st.cache_resource.

Two groups of models are kept:
  1. DIAGNOSTIC models - the notebook's exact pipelines (same features, same 80/20 split, SEED=42).
     They exist only to draw curves the notebook did not export as CSV
     (actual-vs-predicted, residuals, ROC, confusion matrix, feature importance, precision/recall).
  2. PREDICTOR models - Gradient Boosting on the 10 inputs of the prediction form
     (A = without impressions, B = with impressions), fitted on the same training split.
"""
from __future__ import annotations

import warnings
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import sklearn
import streamlit as st
from sklearn.dummy import DummyClassifier, DummyRegressor
from sklearn.ensemble import (HistGradientBoostingClassifier, HistGradientBoostingRegressor,
                              RandomForestClassifier, RandomForestRegressor)
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import (accuracy_score, confusion_matrix, f1_score, mean_absolute_error, precision_score,
                             r2_score, recall_score, roc_auc_score, roc_curve)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

from utils.data_loader import MODEL_DIR
from utils.preprocessing import (CAT_COLS, FEATURES, FORM_CATS, FORM_FEATURES, SEED, high_cut, make_pre)

BUNDLE_PATH = MODEL_DIR / "model_bundle.joblib"
REG_NAMES = ["Ridge regression", "Random Forest", "Gradient Boosting"]
REQUIRED_BUNDLE_KEYS = {"sklearn_version", "n_train", "n_test", "high_cut", "reg", "clf", "importance", "predictor"}


class ModelBundleError(RuntimeError):
    """The saved model file is missing, unreadable or was made by another environment."""


def _reg(name, pre):
    m = {"Baseline (mean)": DummyRegressor(),
         "Ridge regression": Ridge(alpha=10),
         "Random Forest": RandomForestRegressor(n_estimators=100, min_samples_leaf=20, max_features=0.3, n_jobs=2, random_state=SEED),
         "Gradient Boosting": HistGradientBoostingRegressor(max_depth=4, learning_rate=0.05, max_iter=200, random_state=SEED)}[name]
    return Pipeline([("p", pre), ("m", m)])


def _clf(name, pre):
    m = {"Baseline (majority)": DummyClassifier(strategy="prior"),
         "Logistic Regression": LogisticRegression(max_iter=1000, C=0.5),
         "Random Forest": RandomForestClassifier(n_estimators=100, min_samples_leaf=20, max_features=0.3, n_jobs=2, random_state=SEED),
         "Gradient Boosting": HistGradientBoostingClassifier(max_depth=4, learning_rate=0.05, max_iter=200, random_state=SEED)}[name]
    return Pipeline([("p", pre), ("m", m)])


def train_bundle(d: pd.DataFrame) -> dict:
    """Train everything. Mirrors the notebook (section 7-9)."""
    warnings.filterwarnings("ignore")
    train_idx, test_idx = train_test_split(d.index, test_size=0.2, random_state=SEED)
    train, test = d.loc[train_idx], d.loc[test_idx]
    bundle = {"sklearn_version": sklearn.__version__, "n_train": len(train), "n_test": len(test),
              "high_cut": high_cut(d), "reg": {}, "clf": {}, "importance": {}}

    # ---------- 1. diagnostics (notebook pipelines) ----------
    for fs, feats in FEATURES.items():
        pre_args = feats
        for name in REG_NAMES:
            mdl = _reg(name, make_pre(pre_args)).fit(train[feats], train.target_log)
            p = mdl.predict(test[feats])
            bundle["reg"][(fs, name)] = {
                "y_true": test.target_log.to_numpy(), "y_pred": p,
                "test_r2": r2_score(test.target_log, p),
                "mae_rate": mean_absolute_error(test.engagement_rate, np.expm1(p)),
                "rmse_rate": float(np.sqrt(np.mean((test.engagement_rate.to_numpy() - np.expm1(p)) ** 2)))}
            if name == "Gradient Boosting":
                pi = permutation_importance(mdl, test[feats], test.target_log, n_repeats=5,
                                            random_state=SEED, scoring="r2", n_jobs=1)
                bundle["importance"][fs] = pd.Series(pi.importances_mean, index=feats).sort_values(ascending=False)
        for name in ["Logistic Regression", "Random Forest", "Gradient Boosting"]:
            mdl = _clf(name, make_pre(pre_args)).fit(train[feats], train.high_engagement)
            proba = mdl.predict_proba(test[feats])[:, 1]
            yt = test.high_engagement.to_numpy()
            pred = (proba >= 0.5).astype(int)
            fpr, tpr, _ = roc_curve(yt, proba)
            bundle["clf"][(fs, name)] = {
                "y_true": yt, "proba": proba, "fpr": fpr, "tpr": tpr,
                "auc": roc_auc_score(yt, proba), "accuracy": accuracy_score(yt, pred),
                "precision": precision_score(yt, pred, zero_division=0),
                "recall": recall_score(yt, pred, zero_division=0),
                "f1": f1_score(yt, pred, zero_division=0),
                "cm": confusion_matrix(yt, pred, labels=[0, 1])}

    # ---------- 2. predictor models (prediction form inputs) ----------
    bundle["predictor"] = {}
    for key, feats in FORM_FEATURES.items():
        r = _reg("Gradient Boosting", make_pre(feats, FORM_CATS)).fit(train[feats], train.target_log)
        c = _clf("Gradient Boosting", make_pre(feats, FORM_CATS)).fit(train[feats], train.high_engagement)
        pr, pc = r.predict(test[feats]), c.predict_proba(test[feats])[:, 1]
        bundle["predictor"][key] = {
            "reg": r, "clf": c, "features": feats,
            "test_r2": r2_score(test.target_log, pr),
            "test_auc": roc_auc_score(test.high_engagement, pc)}
    return bundle


@st.cache_resource(show_spinner="Loading saved models...")
def get_bundle(_d: pd.DataFrame, data_key: int) -> dict:
    """Load and cache the saved models. Never train from a page or button.

    Raises ModelBundleError with a clear instruction when the file cannot be used.
    `data_key` is the number of rows the bundle must have been trained on.
    """
    if not BUNDLE_PATH.exists():
        raise ModelBundleError(
            f"No saved models were found at `{BUNDLE_PATH}`. Run `python train_models.py` once, "
            "then reload the app.")
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")       # version mismatch is checked below
            bundle = joblib.load(BUNDLE_PATH)
    except Exception as exc:
        raise ModelBundleError(
            f"The saved model file could not be read ({type(exc).__name__}: {exc}). "
            "Run `python train_models.py` to rebuild it.") from exc
    if not isinstance(bundle, dict) or not REQUIRED_BUNDLE_KEYS.issubset(bundle):
        raise ModelBundleError("The saved model file is incomplete. Run `python train_models.py` to rebuild it.")
    if bundle.get("sklearn_version") != sklearn.__version__:
        raise ModelBundleError(
            f"The saved models were trained with scikit-learn {bundle.get('sklearn_version')}, but this "
            f"environment has {sklearn.__version__}. Run `python train_models.py` once, then reload the app.")
    if bundle["n_train"] + bundle["n_test"] != data_key:
        raise ModelBundleError(
            f"The saved models were trained on {bundle['n_train'] + bundle['n_test']:,} rows, but the dataset "
            f"now has {data_key:,}. Run `python train_models.py` to retrain on the current data.")
    return bundle


def predict_one(bundle: dict, d: pd.DataFrame, inputs: dict) -> dict:
    """Predict for a single post. Uses the SAME columns / transforms as training."""
    out = {}
    row = pd.DataFrame([{**{k: inputs[k] for k in FORM_CATS},
                         "hour": inputs["hour"], "n_hashtags": inputs["n_hashtags"],
                         "has_mention": int(inputs["has_mention"]),
                         "log_impressions": float(np.log1p(inputs["impressions"]))}])
    for key in ("A", "B"):
        pm = bundle["predictor"][key]
        X = row[pm["features"]]
        out[key] = {"rate": float(np.expm1(pm["reg"].predict(X)[0])),
                    "prob": float(pm["clf"].predict_proba(X)[0, 1])}
    return out


def reproduction_check(bundle: dict, reg_csv, clf_csv):
    """Max absolute difference between recomputed test metrics and the notebook's exported CSVs."""
    diffs = []
    if reg_csv is not None:
        reg_metrics = {"Test R2 (log)": "test_r2", "Test MAE (rate)": "mae_rate", "Test RMSE (rate)": "rmse_rate"}
        for (fs, name), v in bundle["reg"].items():
            row = reg_csv[(reg_csv.feature_set == fs) & (reg_csv.model == name)]
            if len(row):
                for column, key in reg_metrics.items():
                    if column in row.columns:
                        diffs.append(abs(row[column].iloc[0] - v[key]))
    if clf_csv is not None:
        clf_metrics = {"ROC-AUC": "auc", "Accuracy": "accuracy", "F1": "f1"}
        for (fs, name), v in bundle["clf"].items():
            row = clf_csv[(clf_csv.feature_set == fs) & (clf_csv.model == name)]
            if len(row):
                for column, key in clf_metrics.items():
                    if column in row.columns:
                        diffs.append(abs(row[column].iloc[0] - v[key]))
    return max(diffs) if diffs else None
