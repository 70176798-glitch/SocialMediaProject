"""Top header shown on every page: title, welcome text, date, dataset info, active filters."""
from datetime import date

import streamlit as st


def header(title, subtitle, df, f, flt, defaults, show_filters=True):
    chips = []
    if show_filters:
        if set(flt["platforms"]) != set(defaults["platforms"]):
            chips.append("Platform: " + (", ".join(flt["platforms"]) or "none"))
        if set(flt["topics"]) != set(defaults["topics"]):
            chips.append("Topic: " + (", ".join(flt["topics"]) or "none"))
        if set(flt["sentiments"]) != set(defaults["sentiments"]):
            chips.append("Sentiment: " + (", ".join(flt["sentiments"]) or "none"))
        if set(flt["phases"]) != set(defaults["phases"]):
            chips.append("Phase: " + (", ".join(flt["phases"]) or "none"))
        if tuple(flt["date_range"]) != tuple(defaults["date_range"]):
            chips.append(f"{flt['date_range'][0]:%d %b %Y} → {flt['date_range'][1]:%d %b %Y}")
        chips_html = "".join(f'<span class="chip">{c}</span>' for c in chips) or '<span class="chip">All data · no filters</span>'
    else:
        chips_html = ""
    shown = f"{len(f):,} of {len(df):,} posts" if show_filters else f"{len(df):,} posts"
    source_cols = df.attrs.get("n_source_cols", 28)
    meta = (f'<span class="meta-pill">📅 <b>{date.today():%A, %d %B %Y}</b></span>'
            f'<span class="meta-pill">🗂 <b>{shown}</b> · {source_cols} source columns</span>'
            f'<span class="meta-pill">🕒 {df.timestamp.min():%b %Y} – {df.timestamp.max():%b %Y}</span>'
            f'<span class="meta-pill">📱 <b>{df.platform.nunique()}</b> platforms</span>')
    st.markdown(f'<div class="page-header"><div><h1>{title}</h1><div class="sub">{subtitle}</div>'
                f'<div style="margin-top:.5rem">{meta}</div><div>{chips_html}</div></div></div>', unsafe_allow_html=True)
