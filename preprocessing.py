"""Feature engineering + feature sets. Mirrors the notebook (sections 4 and 7) exactly,
so the dashboard and the notebook always agree."""
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler

SEED = 42

# ---- Notebook feature sets (used for the Model Performance page) ----
CAT_COLS = ["platform", "topic_category", "day_of_week", "day_part", "sentiment_label", "emotion_type",
            "campaign_phase", "brand_name", "campaign_name", "language", "location"]
NUM_PRE = ["hour", "month", "is_weekend", "n_hashtags", "has_mention", "text_length", "n_keywords",
           "sentiment_score", "toxicity_score", "user_past_sentiment_avg", "user_engagement_growth",
           "buzz_change_rate"]
FEATURES = {"A: pre-publication": CAT_COLS + NUM_PRE,
            "B: with exposure (impressions)": CAT_COLS + NUM_PRE + ["log_impressions"]}

# ---- Smaller feature set = the 10 inputs of the prediction form ----
FORM_CATS = ["platform", "topic_category", "day_of_week", "sentiment_label", "emotion_type", "campaign_phase"]
FORM_NUMS_A = ["hour", "n_hashtags", "has_mention"]
FORM_NUMS_B = FORM_NUMS_A + ["log_impressions"]
FORM_FEATURES = {"A": FORM_CATS + FORM_NUMS_A, "B": FORM_CATS + FORM_NUMS_B}


def engineer_features(raw: pd.DataFrame) -> pd.DataFrame:
    d = raw.copy()
    d.attrs["n_source_cols"] = raw.shape[1]
    d["hour"] = d.timestamp.dt.hour
    d["month"] = d.timestamp.dt.month
    d["year_month"] = d.timestamp.dt.to_period("M").astype(str)
    d["date"] = d.timestamp.dt.normalize()
    d["is_weekend"] = d.timestamp.dt.day_of_week.isin([5, 6]).astype(int)
    d["day_part"] = pd.cut(d.hour, bins=[-1, 5, 11, 17, 23],
                           labels=["Night (0-5)", "Morning (6-11)", "Afternoon (12-17)", "Evening (18-23)"]).astype(str)
    d["n_hashtags"] = d.hashtags.fillna("").apply(lambda s: len([h for h in s.split(",") if h.strip()]))
    d["has_mention"] = d.mentions.notna().astype(int)
    d["text_length"] = d.text_content.str.len()
    d["n_keywords"] = d.keywords.fillna("").apply(lambda s: len([k for k in s.split(",") if k.strip()]))
    d["log_impressions"] = np.log1p(d.impressions)
    d["target_log"] = np.log1p(d.engagement_rate)
    d["high_engagement"] = (d.engagement_rate >= high_cut(d)).astype(int)
    return d


def high_cut(d: pd.DataFrame) -> float:
    """Top-25% threshold (75th percentile of engagement rate) as defined in the notebook."""
    return float(d.engagement_rate.quantile(0.75))


def make_pre(features, cat_cols=None):
    cat_cols = CAT_COLS if cat_cols is None else cat_cols
    cats = [c for c in features if c in cat_cols]
    nums = [c for c in features if c not in cat_cols]
    return ColumnTransformer([
        ("cat", OneHotEncoder(handle_unknown="ignore", min_frequency=20, sparse_output=False), cats),
        ("num", StandardScaler(), nums)])


def apply_filters(d: pd.DataFrame, flt: dict) -> pd.DataFrame:
    """Apply the global sidebar filters. Empty selection = no restriction is NOT assumed:
    an empty list gives an empty frame (the page then shows an empty-state message)."""
    f = d
    f = f[f.platform.isin(flt["platforms"])]
    f = f[f.topic_category.isin(flt["topics"])]
    f = f[f.sentiment_label.isin(flt["sentiments"])]
    f = f[f.campaign_phase.isin(flt["phases"])]
    lo, hi = flt["date_range"]
    f = f[(f.timestamp.dt.date >= lo) & (f.timestamp.dt.date <= hi)]
    return f
