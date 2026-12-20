import streamlit as st

from components import charts
from utils.data_loader import DAYS


def render(f, df, flt):
    st.caption("Colour = median engagement rate. Hover a cell to see the exact value. Cells with few posts are less reliable.")
    with st.container(border=True):
        p = f.pivot_table(index="platform", columns="day_of_week", values="engagement_rate", aggfunc="median").reindex(columns=DAYS)
        charts.heatmap(p.dropna(axis=1, how="all"), "Platform × day of week", height=360, key="hm1")
    with st.container(border=True):
        p2 = f.pivot_table(index="platform", columns="topic_category", values="engagement_rate", aggfunc="median")
        charts.heatmap(p2, "Platform × topic category", height=360, key="hm2")
    with st.container(border=True):
        p3 = f.pivot_table(index="day_of_week", columns="hour", values="engagement_rate", aggfunc="median").reindex(DAYS).dropna(how="all")
        charts.heatmap(p3, "Day of week × hour of day", height=400, key="hm3", xtitle="Hour of day", text=False)
        n = f.groupby(["day_of_week", "hour"]).size()
        st.caption(f"Hour × day grid: {n.min()}–{n.max()} posts per cell in the current selection. "
                   "Posting hour is available in the dataset (taken from the post timestamp).")
