import pandas as pd
import streamlit as st

from components import charts
from components.filters import select_all
from components.metric_cards import section
from utils.data_loader import PHASE_ORDER


def _agg(g, col):
    return g.groupby(col).agg(posts=("post_id", "count"), median_er=("engagement_rate", "median")).reset_index()


def render(f, df, flt):
    c1, c2 = st.columns(2)
    with c1:
        topics = select_all("Filter by topic", sorted(f.topic_category.unique()), "ca_topic")
    with c2:
        brands = select_all("Filter by brand", sorted(f.brand_name.unique()), "ca_brand")
    g = f[f.topic_category.isin(topics) & f.brand_name.isin(brands)]
    if g.empty:
        st.info("No posts match the selected topic/brand combination.")
        return
    st.caption(f"{len(g):,} posts in this view.")

    a, b = st.columns(2)
    with a, st.container(border=True):
        charts.bar(_agg(g, "topic_category"), "topic_category", "median_er", "Engagement by topic (median rate)", "Median engagement rate", fmt=".4f", key="ca_topic_c")
    with b, st.container(border=True):
        charts.bar(_agg(g, "brand_name"), "brand_name", "median_er", "Engagement by brand (median rate)", "Median engagement rate",
                   fmt=".4f", single_color="#38BDF8", key="ca_brand_c")

    with st.container(border=True):
        camp = _agg(g, "campaign_name")
        charts.bar(camp, "campaign_name", "median_er", "Engagement by campaign (median rate)", "Median engagement rate",
                   horizontal=True, height=max(380, 24 * len(camp) + 80), fmt=".4f", single_color="#22C55E", key="ca_camp")

    a, b, c = st.columns(3)
    with a, st.container(border=True):
        charts.donut(g.sentiment_label.value_counts().rename_axis("s").reset_index(name="posts"), "s", "posts", "Sentiment distribution", key="ca_sent")
    with b, st.container(border=True):
        e = g.emotion_type.value_counts().rename_axis("emotion").reset_index(name="posts")
        charts.bar(e, "emotion", "posts", "Emotion distribution", "Posts", fmt=",.0f", single_color="#F472B6", key="ca_emo")
    with c, st.container(border=True):
        ph = _agg(g, "campaign_phase")
        charts.bar(ph, "campaign_phase", "median_er", "Campaign phase (median rate)", "Median engagement rate",
                   order=[p for p in PHASE_ORDER if p in set(ph.campaign_phase)], fmt=".4f", single_color="#F59E0B", key="ca_phase")
    st.caption("Median engagement rates are close across every content category; the notebook's Kruskal-Wallis tests found no statistically significant differences (p > 0.05).")
