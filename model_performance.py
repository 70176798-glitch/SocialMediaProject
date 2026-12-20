import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from components import charts
from components.metric_cards import callout, kpi_row, section
from components.theme import PRIMARY, SECONDARY, SUCCESS, WARN, pal
from utils.data_loader import load_dashboard_csv
from utils.model_loader import get_bundle, reproduction_check

FS_A, FS_B = "A: pre-publication", "B: with exposure (impressions)"
FS_SHORT = {FS_A: "A · pre-publication", FS_B: "B · with impressions"}


def _best(df_, fs, col, trained_only=True):
    d = df_[df_.feature_set == fs]
    if trained_only:
        d = d[~d.model.str.startswith("Baseline")]
    return d.loc[d[col].idxmax()]


def render(f, df, flt):
    reg = load_dashboard_csv("model_results_regression.csv")
    clf = load_dashboard_csv("model_results_classification.csv")
    if reg is None or clf is None:
        st.error("`dashboard_data/model_results_regression.csv` or `model_results_classification.csv` is missing. "
                 "Open the notebook, run all cells, and keep the exported `dashboard_data/` folder next to `app.py`.")
        return
    bundle = get_bundle(df, len(df))
    ra, rb = _best(reg, FS_A, "Test R2 (log)"), _best(reg, FS_B, "Test R2 (log)")
    ca, cb = _best(clf, FS_A, "ROC-AUC"), _best(clf, FS_B, "ROC-AUC")

    callout(f"<b>Key finding.</b> Using only information known <i>before</i> publishing (set A), no model beats the baseline: best regression "
            f"R² = <b>{ra['Test R2 (log)']:.3f}</b> and best classification ROC-AUC = <b>{ca['ROC-AUC']:.3f}</b> (0.5 = random guessing). "
            f"Adding <b>impressions</b> (set B) lifts these to R² = <b>{rb['Test R2 (log)']:.3f}</b> and ROC-AUC = <b>{cb['ROC-AUC']:.3f}</b>. "
            "This is expected: engagement rate = (likes + comments + shares) ÷ impressions, so impressions is the denominator of the target. "
            "The models therefore <b>cannot predict engagement from content attributes alone</b>; the high scores in set B come almost entirely from impressions.", "warn")

    kpi_row([
        dict(label="Regression R² · A (no impressions)", value=f"{ra['Test R2 (log)']:.3f}", note=f"best trained: {ra['model']}", icon="📉", tint="warn"),
        dict(label="Regression R² · B (with impressions)", value=f"{rb['Test R2 (log)']:.3f}", note=f"best: {rb['model']}", icon="📈", tint="success"),
        dict(label="ROC-AUC · A (no impressions)", value=f"{ca['ROC-AUC']:.3f}", note=f"best trained: {ca['model']}", icon="🎲", tint="warn"),
        dict(label="ROC-AUC · B (with impressions)", value=f"{cb['ROC-AUC']:.3f}", note=f"best: {cb['model']}", icon="🎯", tint="success"),
    ])

    tab_r, tab_c, tab_n, tab_g = st.tabs(["Regression models", "Classification models", "Method & notes", "Metric glossary"])

    # ------------------------------------------------------------------ regression
    with tab_r:
        section("Predict engagement rate", "Target: log1p(engagement rate). R² is on that log scale; MAE and RMSE are converted back to the original rate. "
                                          "80/20 hold-out test set; CV = 5-fold cross-validation on the training part.")
        with st.container(border=True):
            r = reg.copy()
            r["feature_set"] = r.feature_set.map(FS_SHORT)
            st.dataframe(r, hide_index=True, width="stretch", column_config={
                "feature_set": "Feature set", "model": "Model",
                "CV R2 (log)": st.column_config.NumberColumn("CV R²", format="%.4f"),
                "Test R2 (log)": st.column_config.NumberColumn("Test R²", format="%.4f"),
                "Test MAE (rate)": st.column_config.NumberColumn("MAE", format="%.4f"),
                "Test RMSE (rate)": st.column_config.NumberColumn("RMSE", format="%.4f")})
        a, b = st.columns(2)
        with a, st.container(border=True):
            charts.bar(r, "model", "Test R2 (log)", "Model comparison — test R²", "R² (log scale)", color="feature_set", fmt=".3f", key="rg_r2")
        with b, st.container(border=True):
            cv = r.melt(id_vars=["feature_set", "model"], value_vars=["CV R2 (log)", "Test R2 (log)"], var_name="split", value_name="R²")
            cv["split"] = cv.split.str.replace(" R2 (log)", "", regex=False)
            cv = cv[cv.feature_set == FS_SHORT[FS_B]]
            charts.bar(cv, "model", "R²", "Cross-validation vs test R² (set B)", "R²", color="split", fmt=".3f", key="rg_cv")
        a, b = st.columns(2)
        with a, st.container(border=True):
            m = r.melt(id_vars=["feature_set", "model"], value_vars=["Test MAE (rate)", "Test RMSE (rate)"], var_name="metric", value_name="value")
            m = m[m.feature_set == FS_SHORT[FS_B]]
            charts.bar(m, "model", "value", "Error metrics (set B, original rate scale)", "Error", color="metric", fmt=".3f", key="rg_err")
        with b, st.container(border=True):
            m = r.melt(id_vars=["feature_set", "model"], value_vars=["Test MAE (rate)", "Test RMSE (rate)"], var_name="metric", value_name="value")
            m = m[m.feature_set == FS_SHORT[FS_A]]
            charts.bar(m, "model", "value", "Error metrics (set A, original rate scale)", "Error", color="metric", fmt=".3f", key="rg_errA")
        st.caption("RMSE is much larger than MAE because a few posts have extreme rates (maximum ≈ 32). The baseline always predicts the mean.")

        section("Diagnostics for a selected model", "Recomputed live from the notebook's pipeline (same features, same split, seed 42).")
        c1, c2 = st.columns(2)
        fs = c1.selectbox("Feature set", [FS_A, FS_B], index=1, format_func=FS_SHORT.get, key="rg_fs")
        mdl = c2.selectbox("Model", ["Gradient Boosting", "Random Forest", "Ridge regression"], key="rg_m")
        d = bundle["reg"][(fs, mdl)]
        resid = d["y_true"] - d["y_pred"]
        a, b = st.columns(2)
        with a, st.container(border=True):
            fig = go.Figure(go.Scattergl(x=d["y_true"], y=d["y_pred"], mode="markers",
                                         marker=dict(size=4, color=PRIMARY, opacity=.4), name="test posts",
                                         hovertemplate="Actual: %{x:.3f}<br>Predicted: %{y:.3f}<extra></extra>"))
            lim = [float(min(d["y_true"].min(), d["y_pred"].min())), float(max(d["y_true"].max(), d["y_pred"].max()))]
            fig.add_trace(go.Scatter(x=lim, y=lim, mode="lines", line=dict(color=SECONDARY, dash="dash"), name="perfect prediction"))
            fig.update_layout(title=f"Actual vs predicted — {mdl}, {FS_SHORT[fs]}", xaxis_title="Actual log1p(rate)", yaxis_title="Predicted log1p(rate)")
            charts.show(fig, 360, key="rg_avp")
        with b, st.container(border=True):
            fig = px.histogram(x=resid, nbins=60, title="Residuals (actual − predicted)")
            fig.update_traces(marker_color=SECONDARY)
            fig.update_layout(xaxis_title="Residual (log scale)", yaxis_title="Test posts")
            charts.show(fig, 360, key="rg_res")
        st.caption(f"Test R² = {d['test_r2']:.3f} · MAE = {d['mae_rate']:.3f} · RMSE = {d['rmse_rate']:.3f} on {bundle['n_test']:,} held-out posts. "
                   + ("With no impressions the points form a flat horizontal band: the model has nothing to learn from." if fs == FS_A else ""))
        with st.container(border=True):
            imp = bundle["importance"][fs].head(10).iloc[::-1].reset_index()
            imp.columns = ["feature", "importance"]
            fig = px.bar(imp, x="importance", y="feature", orientation="h", title=f"Feature importance — permutation, Gradient Boosting ({FS_SHORT[fs]})")
            fig.update_traces(marker_color=PRIMARY)
            fig.update_layout(xaxis_title="Drop in R² when the feature is shuffled", yaxis_title=None)
            charts.show(fig, 380, key="rg_imp", grid_y=False)
            st.caption("Feature importance is shown for the Gradient Boosting regressor (as in the notebook). In set B, impressions dominate; every other feature is close to zero.")

    # ------------------------------------------------------------------ classification
    with tab_c:
        section("Predict top-25% engagement", f"Label: engagement rate ≥ {bundle['high_cut']:.4f} (75th percentile) = high engagement. "
                                              "Threshold for precision/recall/confusion matrix = 0.5. Test set: "
                                              f"{bundle['n_test']:,} posts (≈ 25% positives).")
        rows = []
        for _, rr in clf.iterrows():
            v = bundle["clf"].get((rr.feature_set, rr.model))
            rows.append({"Feature set": FS_SHORT[rr.feature_set], "Model": rr.model, "Accuracy": rr.Accuracy,
                         "Precision": v["precision"] if v else np.nan, "Recall": v["recall"] if v else np.nan,
                         "F1": rr.F1, "ROC-AUC": rr["ROC-AUC"]})
        ct = pd.DataFrame(rows)
        with st.container(border=True):
            st.dataframe(ct, hide_index=True, width="stretch", column_config={
                k: st.column_config.NumberColumn(format="%.4f") for k in ["Accuracy", "Precision", "Recall", "F1", "ROC-AUC"]})
            st.caption("Accuracy, F1 and ROC-AUC come from the notebook's exported CSV. Precision and recall are recomputed here with the same models and split "
                       "(the baseline predicts 'not high' for every post, so it has no precision / zero recall). Note that a model always saying 'not high' already scores 75% accuracy.")
        a, b = st.columns(2)
        with a, st.container(border=True):
            charts.bar(ct, "Model", "ROC-AUC", "Model comparison — ROC-AUC", "ROC-AUC", color="Feature set", fmt=".3f", key="cl_auc")
        with b, st.container(border=True):
            charts.bar(ct, "Model", "F1", "Model comparison — F1 score", "F1", color="Feature set", fmt=".3f", key="cl_f1")

        section("Diagnostics for a selected feature set")
        fs = st.selectbox("Feature set", [FS_A, FS_B], index=1, format_func=FS_SHORT.get, key="cl_fs")
        a, b = st.columns(2)
        with a, st.container(border=True):
            fig = go.Figure()
            for i, name in enumerate(["Logistic Regression", "Random Forest", "Gradient Boosting"]):
                v = bundle["clf"][(fs, name)]
                fig.add_trace(go.Scatter(x=v["fpr"], y=v["tpr"], mode="lines", name=f"{name} (AUC {v['auc']:.3f})", line=dict(width=2.4)))
            fig.add_trace(go.Scatter(x=[0, 1], y=[0, 1], mode="lines", name="chance", line=dict(color="#94A3B8", dash="dash")))
            fig.update_layout(title=f"ROC curves — {FS_SHORT[fs]}", xaxis_title="False positive rate", yaxis_title="True positive rate",
                              legend=dict(orientation="h", y=-0.22, x=0))
            charts.show(fig, 400, key="cl_roc", legend=dict(orientation="h", y=-0.24, x=0))
        with b, st.container(border=True):
            mdl = st.selectbox("Model for confusion matrix", ["Gradient Boosting", "Random Forest", "Logistic Regression"], key="cl_cm_m")
            cm = bundle["clf"][(fs, mdl)]["cm"]
            lab = ["Not high", "High"]
            fig = px.imshow(cm, x=[f"Predicted {l}" for l in lab], y=[f"Actual {l}" for l in lab], text_auto=True, aspect="auto",
                            color_continuous_scale=[[0, pal()["heat"][0]], [1, PRIMARY]], title=f"Confusion matrix — {mdl}")
            fig.update_layout(coloraxis_showscale=False)
            fig.update_traces(textfont_size=18)
            charts.show(fig, 330, key="cl_cm", grid_y=False)
        with st.container(border=True):
            perf = pd.DataFrame([{"Model": n, "Metric": k, "Score": bundle["clf"][(fs, n)][key]}
                                 for n in ["Logistic Regression", "Random Forest", "Gradient Boosting"]
                                 for k, key in [("Accuracy", "accuracy"), ("Precision", "precision"), ("Recall", "recall"), ("F1", "f1")]])
            charts.bar(perf, "Model", "Score", f"Classification performance — {FS_SHORT[fs]}", "Score", color="Metric", fmt=".2f", key="cl_perf")
        if fs == FS_A:
            st.caption("Without impressions the ROC curves hug the diagonal (AUC ≈ 0.5) and the models predict almost no posts as 'high' — they cannot tell high from normal posts.")

    # ------------------------------------------------------------------ notes
    with tab_n:
        diff = reproduction_check(bundle, reg, clf)
        st.markdown(f"""
**Where these numbers come from**
- Tables and bar charts of R², MAE, RMSE, CV R², accuracy, F1 and ROC-AUC are read directly from `dashboard_data/model_results_*.csv`, exported by the notebook.
- The notebook did not export curves, confusion matrices, precision/recall or feature importance. These are recomputed here by re-running the notebook's pipelines
  (same 80/20 split, seed 42, same hyper-parameters). Check: every recomputed test metric (R², MAE, RMSE, accuracy, F1 and ROC-AUC) differs from the CSV by at most **{diff:.1e}**, so they reproduce the notebook.
- Models are trained once and saved to `models/model_bundle.joblib`; they are not retrained when you use the app.

**Feature sets**
- **A · pre-publication:** platform, topic, brand, campaign, phase, language, location, emotion, sentiment, time features, hashtag/mention/text features, user-history features.
- **B · with impressions:** A + log(impressions).
- Likes, comments and shares are never used as inputs: engagement rate is (to rounding) exactly their sum divided by impressions, so using them would be target leakage.

**Limitations**
- Random (not time-based) train/test split.
- The dataset appears synthetic: platform, topic, timing and sentiment show no relationship with engagement.
- High scores in set B should be read as "impressions explains the rate arithmetically", not as proof the model understands what makes content engaging.
""")
        st.info(
            "**How to explain this to the instructor**\n"
            "- **Pre-publication features (Set A) have no signal:** R² ≈ -0.006 and ROC-AUC ≈ 0.49 because platform, topic, timing, and sentiment in this dataset are independent of engagement.\n"
            "- **Set B scores are driven by the denominator:** Adding `impressions` raises R² to ~0.917 and ROC-AUC to ~0.975 only because `engagement_rate = (likes + comments + shares) / impressions`.\n"
            "- **No target leakage:** Interaction counts (`likes`, `comments`, `shares`) are excluded from all models, and every metric on this page reproduces the notebook's exported CSVs."
        )

    # ------------------------------------------------------------------ glossary
    with tab_g:
        section("Metric glossary", "Short definitions for the numbers used on this page.")
        st.markdown("""
**R² (coefficient of determination)** — how much of the variation in the target a regression model explains.
1 is perfect, 0 means no better than always predicting the average, and a negative value is worse than that average.
On this page R² is measured on `log1p(engagement rate)`.

**MAE (mean absolute error)** — the average size of the prediction error, in the same units as the target.
Here it is converted back to engagement-rate units, so lower is better.

**RMSE (root mean squared error)** — similar to MAE but squares the errors before averaging, so a few large
mistakes count much more. Lower is better.

**ROC-AUC** — for classification, the chance that the model gives a higher score to a randomly chosen high-engagement
post than to a randomly chosen other post. 0.5 is random guessing and 1 is perfect ranking.

**Precision** — of the posts the model predicts as high engagement, the fraction that really are high engagement.
High precision means few false alarms.

**Recall** — of all the posts that really are high engagement, the fraction the model finds. High recall means few missed posts.

**Accuracy / F1** — accuracy is the overall fraction of correct labels; F1 balances precision and recall. These are shown
because the notebook exported them, but accuracy alone is misleading when 75% of posts are in the "not high" class.
""")
        st.caption("Precision and recall on this page use the 0.5 probability threshold and the high-engagement (top-25%) class. "
                   "They are recomputed from the same saved pipelines because the notebook did not export them.")
