import streamlit as st

from components import charts
from components.filters import select_all
from components.metric_cards import section


def render(f, df, flt):
    options = sorted(f.platform.unique())
    chosen = select_all("Select platforms to compare", options, "pa_sel")
    g = f[f.platform.isin(chosen)]
    if g.empty:
        st.info("Select at least one platform to see the comparison.")
        return

    t = g.groupby("platform").agg(
        posts=("post_id", "count"), avg_likes=("likes_count", "mean"), avg_comments=("comments_count", "mean"),
        avg_shares=("shares_count", "mean"), avg_impressions=("impressions", "mean"),
        median_er=("engagement_rate", "median"), mean_er=("engagement_rate", "mean")).reset_index()

    a, b = st.columns(2)
    with a, st.container(border=True):
        charts.bar(t, "platform", "median_er", "Median engagement rate by platform", "Median engagement rate", fmt=".4f", key="pa_er")
    with b, st.container(border=True):
        charts.bar(t, "platform", "posts", "Total posts by platform", "Posts", fmt=",.0f", single_color="#38BDF8", key="pa_posts")
    a, b, c = st.columns(3)
    with a, st.container(border=True):
        charts.bar(t, "platform", "avg_likes", "Average likes", None, fmt=",.0f", height=300, key="pa_l")
    with b, st.container(border=True):
        charts.bar(t, "platform", "avg_comments", "Average comments", None, fmt=",.0f", height=300, single_color="#22C55E", key="pa_c")
    with c, st.container(border=True):
        charts.bar(t, "platform", "avg_shares", "Average shares", None, fmt=",.0f", height=300, single_color="#F59E0B", key="pa_s")

    section("Platform comparison table")
    show = t.rename(columns={"platform": "Platform", "posts": "Posts", "avg_likes": "Avg likes", "avg_comments": "Avg comments",
                             "avg_shares": "Avg shares", "avg_impressions": "Avg impressions",
                             "median_er": "Median eng. rate", "mean_er": "Mean eng. rate"})
    st.dataframe(show, hide_index=True, width="stretch",
                 column_config={"Posts": st.column_config.NumberColumn(format="%d"),
                                "Avg likes": st.column_config.NumberColumn(format="%.0f"),
                                "Avg comments": st.column_config.NumberColumn(format="%.0f"),
                                "Avg shares": st.column_config.NumberColumn(format="%.0f"),
                                "Avg impressions": st.column_config.NumberColumn(format="%.0f"),
                                "Median eng. rate": st.column_config.NumberColumn(format="%.4f"),
                                "Mean eng. rate": st.column_config.NumberColumn(format="%.4f")})
    spread = t.median_er.max() - t.median_er.min()
    st.caption(f"Differences between platforms are small (median engagement rate spread: {spread:.4f}). "
               "The mean rate is pulled up by a few posts with very few impressions, so the median is the fairer comparison.")
