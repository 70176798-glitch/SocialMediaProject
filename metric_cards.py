"""KPI cards rendered as one responsive CSS-grid (wraps automatically on small screens)."""
import streamlit as st

TINTS = {"primary": ("rgba(99,102,241,.18)", "#6366F1"), "secondary": ("rgba(56,189,248,.18)", "#38BDF8"),
         "success": ("rgba(34,197,94,.18)", "#22C55E"), "warn": ("rgba(245,158,11,.18)", "#F59E0B"),
         "pink": ("rgba(244,114,182,.18)", "#F472B6"), "violet": ("rgba(167,139,250,.18)", "#A78BFA")}


def kpi_row(items):
    """items: list of dict(label, value, note, icon, tint)"""
    html = ['<div class="kpi-grid">']
    for it in items:
        bg, fg = TINTS[it.get("tint", "primary")]
        html.append(f'<div class="kpi"><div class="top"><span class="lbl">{it["label"]}</span>'
                    f'<span class="ico" style="background:{bg};color:{fg}">{it["icon"]}</span></div>'
                    f'<div class="val">{it["value"]}</div><div class="note">{it["note"]}</div></div>')
    html.append("</div>")
    st.markdown("".join(html), unsafe_allow_html=True)


def section(title, sub=None):
    st.markdown(f'<div class="section-title">{title}</div>' + (f'<div class="section-sub">{sub}</div>' if sub else ""),
                unsafe_allow_html=True)


def callout(text, kind=""):
    st.markdown(f'<div class="callout {kind}">{text}</div>', unsafe_allow_html=True)


def empty_state(msg="No posts match the current filters. Widen the filters in the sidebar or press Reset filters."):
    st.markdown(f'<div class="empty"><div style="font-size:2.4rem">🔍</div><b>No data to display</b><br>{msg}</div>',
                unsafe_allow_html=True)
