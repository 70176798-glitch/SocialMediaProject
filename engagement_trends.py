import pandas as pd
import streamlit as st

from components import charts
from components.metric_cards import section
from utils.data_loader import DAYS, PHASE_ORDER


def render(f, df, flt):
    a, b = st.columns(2)
    m = f.groupby("year_month").agg(posts=("post_id", "count"), median_er=("engagement_rate", "median")).reset_index()
    with a, st.container(border=True):
        charts.line(m, "year_month", "median_er", "Monthly engagement trend (median rate)", "Median engagement rate", key="tr_m")
    wk = (f.set_index("timestamp").resample("W").agg(posts=("post_id", "count"), median_er=("engagement_rate", "median")).reset_index())
    wk = wk[wk.posts > 0]
    with b, st.container(border=True):
        charts.line(wk, "timestamp", "median_er", "Weekly engagement trend (median rate)", "Median engagement rate", key="tr_w")

    dly = f.groupby("date").agg(posts=("post_id", "count")).reset_index()
    with st.container(border=True):
        charts.line(dly, "date", "posts", "Posts by day", "Posts", height=300, key="tr_d", fill=True)

    hr = f.groupby("hour").agg(posts=("post_id", "count"), median_er=("engagement_rate", "median")).reset_index()
    dw = f.groupby("day_of_week").agg(posts=("post_id", "count"), median_er=("engagement_rate", "median")).reset_index()
    a, b = st.columns(2)
    with a, st.container(border=True):
        charts.bar(hr, "hour", "median_er", "Engagement by hour of day (median rate)", "Median engagement rate", key="tr_h")
    with b, st.container(border=True):
        charts.bar(dw, "day_of_week", "median_er", "Engagement by day of week (median rate)", "Median engagement rate",
                   order=DAYS, single_color="#38BDF8", fmt=".4f", key="tr_dow")
    a, b = st.columns(2)
    ph = f.groupby("campaign_phase").agg(posts=("post_id", "count"), median_er=("engagement_rate", "median")).reset_index()
    with a, st.container(border=True):
        charts.bar(ph, "campaign_phase", "median_er", "Engagement by campaign phase (median rate)", "Median engagement rate",
                   order=[p for p in PHASE_ORDER if p in set(ph.campaign_phase)], single_color="#22C55E", fmt=".4f", key="tr_ph")
    with b, st.container(border=True):
        charts.bar(dw, "day_of_week", "posts", "Posting volume by day of week", "Posts", order=DAYS, single_color="#F59E0B", fmt=",.0f", key="tr_dowp")
    st.caption("Weekly points with very few posts (e.g. partial first/last weeks) can look noisy. Use the sidebar date filter to zoom in.")
