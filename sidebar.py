"""Sidebar: brand, navigation, global filters and reset button."""
import streamlit as st

from utils.data_loader import PHASE_ORDER

PAGES = [("📊", "Overview"), ("🌐", "Platform Analytics"), ("🏷️", "Content Analytics"), ("📈", "Engagement Trends"),
         ("🔥", "Heatmaps"), ("🧠", "ML Model Performance"), ("🎯", "Engagement Prediction"),
         ("🗃️", "Dataset Explorer"), ("ℹ️", "About Project")]
LABELS = [f"{i}  {n}" for i, n in PAGES]


def get_defaults(df):
    return dict(platforms=sorted(df.platform.unique()), topics=sorted(df.topic_category.unique()),
                sentiments=sorted(df.sentiment_label.unique()),
                phases=[p for p in PHASE_ORDER if p in set(df.campaign_phase)],
                date_range=(df.timestamp.min().date(), df.timestamp.max().date()))


def _reset(defaults):
    st.session_state["f_platforms"] = defaults["platforms"]
    st.session_state["f_topics"] = defaults["topics"]
    st.session_state["f_sentiments"] = defaults["sentiments"]
    st.session_state["f_phases"] = defaults["phases"]
    st.session_state["f_dates"] = defaults["date_range"]


def render(df):
    defaults = get_defaults(df)
    for key, val in [("f_platforms", defaults["platforms"]), ("f_topics", defaults["topics"]),
                     ("f_sentiments", defaults["sentiments"]), ("f_phases", defaults["phases"]),
                     ("f_dates", defaults["date_range"])]:
        st.session_state.setdefault(key, val)

    with st.sidebar:
        st.markdown('<div class="brand"><div class="logo">📊</div><div><div class="t1">Engagement IQ</div>'
                    '<div class="t2">Social media analytics &amp; ML</div></div></div>', unsafe_allow_html=True)
        st.markdown('<div class="side-label">Navigation</div>', unsafe_allow_html=True)
        choice = st.radio("Navigate", LABELS, key="nav", label_visibility="collapsed")

        st.markdown('<div class="side-label">Global filters</div>', unsafe_allow_html=True)
        platforms = st.multiselect("Platform", defaults["platforms"], key="f_platforms")
        dr = st.date_input("Date range", min_value=defaults["date_range"][0], max_value=defaults["date_range"][1], key="f_dates")
        topics = st.multiselect("Topic category", defaults["topics"], key="f_topics")
        sentiments = st.multiselect("Sentiment", defaults["sentiments"], key="f_sentiments")
        phases = st.multiselect("Campaign phase", defaults["phases"], key="f_phases")
        st.button("↺  Reset filters", on_click=_reset, args=(defaults,), width="stretch")


    # While the user is still picking the 2nd date of a range, fall back to the full range.
    if isinstance(dr, (tuple, list)) and len(dr) == 2:
        date_range = (dr[0], dr[1])
    else:
        date_range = defaults["date_range"]
        with st.sidebar:
            st.caption("Pick an end date to apply the date filter.")
    flt = dict(platforms=platforms, topics=topics, sentiments=sentiments, phases=phases, date_range=date_range)
    return choice.split("  ", 1)[1], flt, defaults
