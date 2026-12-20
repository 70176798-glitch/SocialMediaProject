"""Social Media Engagement Dashboard (Streamlit frontend).

Run:  streamlit run app.py
Needs Social_Media_Engagement_Dataset.csv and dashboard_data/ (created by the notebook) in the same folder.
"""
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

st.set_page_config(page_title="Social Media Engagement Dashboard", page_icon="📊", layout="wide")
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
SEED = 42


@st.cache_data
def load_data():
    d = pd.read_csv("Social_Media_Engagement_Dataset.csv", parse_dates=["timestamp"])
    d["hour"] = d.timestamp.dt.hour
    d["month"] = d.timestamp.dt.month
    d["year_month"] = d.timestamp.dt.to_period("M").astype(str)
    d["n_hashtags"] = d.hashtags.fillna("").apply(lambda s: len([h for h in s.split(",") if h.strip()]))
    d["has_mention"] = d.mentions.notna().astype(int)
    d["log_impressions"] = np.log1p(d.impressions)
    d["target_log"] = np.log1p(d.engagement_rate)
    d["high_engagement"] = (d.engagement_rate >= d.engagement_rate.quantile(0.75)).astype(int)
    return d


CATS = ["platform", "topic_category", "day_of_week", "sentiment_label", "emotion_type", "campaign_phase"]
NUMS = ["hour", "n_hashtags", "has_mention", "log_impressions"]


@st.cache_resource
def train_models(d):
    pre = ColumnTransformer([
        ("c", OneHotEncoder(handle_unknown="ignore", sparse_output=False), CATS),
        ("n", StandardScaler(), NUMS)])
    reg = Pipeline([("p", pre), ("m", HistGradientBoostingRegressor(max_depth=4, learning_rate=0.05, max_iter=200, random_state=SEED))])
    clf = Pipeline([("p", pre), ("m", HistGradientBoostingClassifier(max_depth=4, learning_rate=0.05, max_iter=200, random_state=SEED))])
    X = d[CATS + NUMS]
    reg.fit(X, d.target_log)
    clf.fit(X, d.high_engagement)
    return reg, clf


df = load_data()

# ---------------- sidebar ----------------
st.sidebar.title("📊 Engagement Dashboard")
page = st.sidebar.radio("Page", ["Overview", "Performance", "Heatmaps", "Models", "Prediction tool"])
st.sidebar.markdown("### Filters")
plats = st.sidebar.multiselect("Platform", sorted(df.platform.unique()), default=sorted(df.platform.unique()))
dmin, dmax = df.timestamp.min().date(), df.timestamp.max().date()
dr = st.sidebar.date_input("Date range", (dmin, dmax), min_value=dmin, max_value=dmax)
f = df[df.platform.isin(plats)]
if isinstance(dr, tuple) and len(dr) == 2:
    f = f[(f.timestamp.dt.date >= dr[0]) & (f.timestamp.dt.date <= dr[1])]

if f.empty:
    st.warning("No posts match the selected filters.")
    st.stop()


def bar(col, order=None, title=None):
    g = f.groupby(col).engagement_rate.median().reset_index()
    if order:
        g[col] = pd.Categorical(g[col], order, ordered=True)
        g = g.sort_values(col)
    fig = px.bar(g, x=col, y="engagement_rate", title=title or f"Median engagement rate by {col}")
    fig.update_layout(yaxis_title="Median engagement rate", xaxis_title=None)
    return fig


# ---------------- pages ----------------
if page == "Overview":
    st.title("Social Media Engagement Overview")
    c = st.columns(5)
    c[0].metric("Posts", f"{len(f):,}")
    c[1].metric("Avg likes", f"{f.likes_count.mean():,.0f}")
    c[2].metric("Avg comments", f"{f.comments_count.mean():,.0f}")
    c[3].metric("Avg shares", f"{f.shares_count.mean():,.0f}")
    c[4].metric("Median engagement rate", f"{f.engagement_rate.median():.3f}")
    m = f.groupby("year_month").agg(posts=("post_id", "count"), median_rate=("engagement_rate", "median")).reset_index()
    a, b = st.columns(2)
    a.plotly_chart(px.line(m, x="year_month", y="posts", markers=True, title="Posts per month"), width="stretch")
    b.plotly_chart(px.line(m, x="year_month", y="median_rate", markers=True, title="Median engagement rate per month"), width="stretch")
    st.plotly_chart(px.histogram(f[f.engagement_rate < 2], x="engagement_rate", nbins=60,
                                 title="Engagement rate distribution (rates < 2 shown; heavily right-skewed)"), width="stretch")

elif page == "Performance":
    st.title("Performance Views")
    a, b = st.columns(2)
    a.plotly_chart(bar("platform"), width="stretch")
    b.plotly_chart(bar("topic_category"), width="stretch")
    a, b = st.columns(2)
    a.plotly_chart(bar("day_of_week", DAYS), width="stretch")
    b.plotly_chart(bar("hour"), width="stretch")
    a, b = st.columns(2)
    a.plotly_chart(bar("sentiment_label"), width="stretch")
    b.plotly_chart(bar("campaign_phase"), width="stretch")
    a, b = st.columns(2)
    a.plotly_chart(bar("brand_name"), width="stretch")
    b.plotly_chart(bar("campaign_name"), width="stretch")
    st.info("Differences between groups are small — the notebook's Kruskal-Wallis tests found none statistically significant (p > 0.05).")

elif page == "Heatmaps":
    st.title("Heatmaps (median engagement rate)")
    p = f.pivot_table(index="platform", columns="day_of_week", values="engagement_rate", aggfunc="median").reindex(columns=DAYS)
    st.plotly_chart(px.imshow(p, text_auto=".3f", aspect="auto", color_continuous_scale="Blues", title="Platform × day of week"), width="stretch")
    p2 = f.pivot_table(index="platform", columns="topic_category", values="engagement_rate", aggfunc="median")
    st.plotly_chart(px.imshow(p2, text_auto=".3f", aspect="auto", color_continuous_scale="Blues", title="Platform × topic"), width="stretch")

elif page == "Models":
    st.title("Model Results")
    st.caption("Results come from the notebook (80/20 hold-out + 5-fold CV). A = information known before posting; B = A + impressions.")
    reg = pd.read_csv("dashboard_data/model_results_regression.csv")
    clf = pd.read_csv("dashboard_data/model_results_classification.csv")
    st.subheader("Regression — predict engagement rate")
    st.dataframe(reg.round(3), width="stretch", hide_index=True)
    st.plotly_chart(px.bar(reg, x="model", y="Test R2 (log)", color="feature_set", barmode="group", title="Test R² by model"), width="stretch")
    st.subheader("Classification — top 25% engagement")
    st.dataframe(clf.round(3), width="stretch", hide_index=True)
    st.plotly_chart(px.bar(clf, x="model", y="ROC-AUC", color="feature_set", barmode="group", title="ROC-AUC by model"), width="stretch")
    st.warning("Key takeaway: pre-publication features give no predictive power (R² ≈ 0, AUC ≈ 0.49). "
               "Adding impressions gives R² ≈ 0.92 / AUC ≈ 0.97, mostly because impressions are the denominator of the rate.")

else:
    st.title("Prediction Tool")
    st.caption("Gradient Boosting trained on all 12,000 posts using post attributes plus impressions.")
    reg, clf = train_models(df)
    a, b, c = st.columns(3)
    platform = a.selectbox("Platform", sorted(df.platform.unique()))
    topic = a.selectbox("Topic", sorted(df.topic_category.unique()))
    day = b.selectbox("Day of week", DAYS)
    hour = b.slider("Hour", 0, 23, 12)
    sent = c.selectbox("Sentiment", sorted(df.sentiment_label.unique()))
    emo = c.selectbox("Emotion", sorted(df.emotion_type.unique()))
    phase = a.selectbox("Campaign phase", sorted(df.campaign_phase.unique()))
    imp = b.number_input("Expected impressions", 100, 200000, int(df.impressions.median()), step=500)
    nh = c.slider("Number of hashtags", 0, 5, 1)
    mention = c.checkbox("Contains a mention")
    row = pd.DataFrame([dict(platform=platform, topic_category=topic, day_of_week=day, sentiment_label=sent, emotion_type=emo,
                             campaign_phase=phase, hour=hour, n_hashtags=nh, has_mention=int(mention), log_impressions=np.log1p(imp))])
    rate = float(np.expm1(reg.predict(row[CATS + NUMS])[0]))
    prob = float(clf.predict_proba(row[CATS + NUMS])[0, 1])
    x, y = st.columns(2)
    x.metric("Predicted engagement rate", f"{rate:.3f}", help=f"Dataset median: {df.engagement_rate.median():.3f}")
    y.metric("Probability of high engagement (top 25%)", f"{prob:.0%}")
    st.warning("Caveat: the prediction is driven almost entirely by the impressions you enter. In this (apparently synthetic) dataset, "
               "platform, topic, timing and sentiment add essentially no predictive value.")
