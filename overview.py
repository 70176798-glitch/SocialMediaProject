import pandas as pd
import streamlit as st

from components import charts
from components.metric_cards import kpi_row, section


def render(f, df, flt):
    kpi_row([
        dict(label="Total posts", value=f"{len(f):,}", note=f"{len(f) / len(df):.0%} of the full dataset", icon="📝", tint="primary"),
        dict(label="Average likes", value=f"{f.likes_count.mean():,.0f}", note="per post", icon="👍", tint="secondary"),
        dict(label="Average comments", value=f"{f.comments_count.mean():,.0f}", note="per post", icon="💬", tint="success"),
        dict(label="Average shares", value=f"{f.shares_count.mean():,.0f}", note="per post", icon="🔁", tint="warn"),
        dict(label="Median engagement rate", value=f"{f.engagement_rate.median():.3f}",
             note=f"≈ {f.engagement_rate.median():.1%} of impressions", icon="⚡", tint="pink"),
        dict(label="Platforms", value=f"{f.platform.nunique()}", note=", ".join(sorted(f.platform.unique())), icon="🌐", tint="violet"),
    ])

    m = f.groupby("year_month").agg(posts=("post_id", "count"), median_rate=("engagement_rate", "median")).reset_index()
    a, b = st.columns(2)
    with a, st.container(border=True):
        charts.line(m, "year_month", "posts", "Posts per month", "Posts", key="ov_posts", fill=True)
    with b, st.container(border=True):
        charts.line(m, "year_month", "median_rate", "Median engagement rate per month", "Median engagement rate", key="ov_rate")

    a, b = st.columns([3, 2])
    with a, st.container(border=True):
        clip = f[f.engagement_rate <= 1]
        charts.histogram(clip.engagement_rate, "Engagement rate distribution", key="ov_hist")
        st.caption(f"Showing rates ≤ 1.0 ({len(clip):,} of {len(f):,} posts). The distribution is heavily right-skewed — "
                   f"{(f.engagement_rate > 1).sum():,} posts have more interactions than impressions, which is why the median is used.")
    with b, st.container(border=True):
        charts.donut(f.platform.value_counts().rename_axis("platform").reset_index(name="posts"), "platform", "posts",
                     "Platform distribution", height=345, key="ov_donut")

    with st.container(border=True):
        s = pd.DataFrame({"metric": ["Likes", "Comments", "Shares"],
                          "average per post": [f.likes_count.mean(), f.comments_count.mean(), f.shares_count.mean()]})
        charts.bar(s, "metric", "average per post", "Engagement summary — average interactions per post", "Average per post",
                   height=300, fmt=",.0f", key="ov_sum")
