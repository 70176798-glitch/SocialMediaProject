import pandas as pd
import streamlit as st

from components.metric_cards import kpi_row, section

SEARCH_COLS = ["post_id", "text_content", "hashtags", "mentions", "keywords", "brand_name", "product_name",
               "campaign_name", "location", "user_id"]


def render(d, df, flt):
    n_src = d.attrs.get("n_source_cols", 28)
    raw = d.iloc[:, :n_src]            # original 28 columns only (engineered helper columns are appended after them)
    st.caption("The explorer has its own filters and always shows the original, unmodified dataset (the global sidebar filters do not apply here).")

    c1, c2, c3 = st.columns([2, 2, 2])
    plats = c1.multiselect("Platform", sorted(raw.platform.unique()), default=sorted(raw.platform.unique()), key="de_p")
    topics = c2.multiselect("Topic", sorted(raw.topic_category.unique()), default=sorted(raw.topic_category.unique()), key="de_t")
    lo, hi = raw.timestamp.min().date(), raw.timestamp.max().date()
    dr = c3.date_input("Date", (lo, hi), min_value=lo, max_value=hi, key="de_d")
    q = st.text_input("Search records", placeholder="e.g. Nike, delivery, #Food, user_52nwb0a6 ...", key="de_q")

    g = raw[raw.platform.isin(plats) & raw.topic_category.isin(topics)]
    if isinstance(dr, (tuple, list)) and len(dr) == 2:
        g = g[(g.timestamp.dt.date >= dr[0]) & (g.timestamp.dt.date <= dr[1])]
    elif isinstance(dr, (tuple, list)):
        st.caption("Pick an end date to apply the date filter.")
    if q.strip():
        mask = pd.Series(False, index=g.index)
        for col in SEARCH_COLS:
            # Treat missing values as empty text, so searching for "nan" does not find blank cells.
            values = g[col].astype("string").fillna("")
            mask |= values.str.contains(q.strip(), case=False, regex=False)
        g = g[mask]

    kpi_row([
        dict(label="Rows (filtered)", value=f"{len(g):,}", note=f"of {len(raw):,} total", icon="🧾", tint="primary"),
        dict(label="Columns", value=f"{raw.shape[1]}", note=f"shape {len(g):,} × {raw.shape[1]}", icon="🗂", tint="secondary"),
        dict(label="Missing values", value=f"{int(g.isna().sum().sum()):,}", note="in the filtered rows", icon="❓", tint="warn"),
        dict(label="Duplicate post IDs", value=f"{int(g.post_id.duplicated().sum())}", note="in the filtered rows", icon="🧬", tint="success"),
    ])

    if g.empty:
        st.info("No records match your search and filters.")
        return

    st.download_button("⬇  Download filtered data (CSV)", g.to_csv(index=False).encode("utf-8-sig"),
                       file_name="filtered_social_media_posts.csv", mime="text/csv", key="de_dl")

    t1, t2, t3 = st.tabs(["Dataset preview", "Columns & missing values", "Statistical summary"])
    with t1:
        top = min(1000, len(g))
        n = st.slider("Rows to display", 10, top, min(100, top), key="de_n") if top > 10 else top
        st.dataframe(g.head(n), hide_index=True, width="stretch", height=460)
    with t2:
        info = pd.DataFrame({"column": g.columns, "type": g.dtypes.astype(str).values, "missing": g.isna().sum().values,
                             "missing %": (g.isna().mean() * 100).round(2).values, "unique values": g.nunique().values})
        st.dataframe(info, hide_index=True, width="stretch", height=460)
        st.caption("`mentions` is empty for posts without an @mention - this is genuine information (used for the has-mention feature), not a data error.")
    with t3:
        num = g.select_dtypes("number")
        st.dataframe(num.describe().T.round(4), width="stretch")
        st.markdown("**Categorical columns**")
        cat = g[["platform", "topic_category", "sentiment_label", "emotion_type", "campaign_phase", "brand_name", "language"]].describe().T
        st.dataframe(cat, width="stretch")
