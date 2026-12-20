import streamlit as st

from components.metric_cards import callout, section

MEMBERS = ["Zair Hussain", "Shahwaiz Anjum", "Shayan Amin"]
TECH = ["Python", "Pandas", "NumPy", "Scikit-learn", "Streamlit", "Plotly", "Jupyter Notebook"]


def render(d, df, flt):
    section("Project title")
    st.markdown("### Social Media Engagement Prediction and Performance Analysis Using Machine Learning")

    with st.container(border=True):
        st.markdown(f"""
**Project overview**

This project helps social media managers and marketing teams understand how their content performs. It analyses
**{len(d):,} posts** from **{d.platform.nunique()} platforms** ({", ".join(sorted(d.platform.unique()))}), published between
{d.timestamp.min():%B %Y} and {d.timestamp.max():%B %Y}. It compares platforms, topics, brands and campaigns, studies how engagement changes over time,
and uses machine learning to predict a post's engagement rate and whether it will reach the top 25% of posts.

An honest result is part of the project: information known *before* publishing gives almost no predictive power, while adding impressions makes the models accurate
because impressions are the denominator of the engagement rate. The dashboard shows both cases side by side.
""")

    a, b = st.columns(2)
    with a, st.container(border=True):
        st.markdown("**Objectives**")
        for o in ["Data analysis", "Data visualization", "Statistical testing", "Machine learning", "Regression (predict engagement rate)",
                  "Classification (high vs. normal engagement)", "Engagement prediction"]:
            st.markdown(f"- {o}")
    with b, st.container(border=True):
        st.markdown("**Technologies used**")
        st.markdown("".join(f'<span class="tech">{t}</span>' for t in TECH), unsafe_allow_html=True)
        st.markdown("**How to use the dashboard**")
        st.markdown("- Use the sidebar filters to narrow every analytics page.\n- *ML Model Performance* shows the notebook's results.\n"
                    "- *Engagement Prediction* runs the saved models on your own inputs.")

    section("Group members")
    cols = st.columns(3)
    for c, m in zip(cols, MEMBERS):
        ini = "".join(w[0] for w in m.split())
        c.markdown(f'<div class="member"><div class="av">{ini}</div><b>{m}</b><div style="color:var(--muted);font-size:.85rem">Group member</div></div>', unsafe_allow_html=True)
    st.write("")
    c1, c2 = st.columns(2)
    c1.markdown('<div class="member"><b>Course</b><div style="color:var(--muted)">Machine Learning</div></div>', unsafe_allow_html=True)
    c2.markdown('<div class="member"><b>Supervisor</b><div style="color:var(--muted)">Sir Ali</div></div>', unsafe_allow_html=True)
    st.write("")
    callout("<b>Data note.</b> Charts use the project's real dataset; nothing is simulated. Platform names are exactly those in the data. "
            "The dataset appears to be synthetic, which is one reason content attributes show no relationship with engagement.")
