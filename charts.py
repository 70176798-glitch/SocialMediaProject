"""Reusable Plotly chart helpers. All charts get one consistent look."""
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from components.theme import COLORWAY, PRIMARY, SECONDARY, pal, plotly_layout

ER_LABEL = "Engagement rate"


def style(fig, height=340, grid_y=True, legend=None):
    p = pal()
    layout = plotly_layout()
    if legend:
        # Merge so a chart can move its legend without losing the shared styling.
        layout["legend"] = {**layout["legend"], **legend}
    fig.update_layout(height=height, **layout)
    fig.update_xaxes(showgrid=False, linecolor=p["border"], zeroline=False)
    fig.update_yaxes(showgrid=grid_y, gridcolor=p["grid"], zeroline=False)
    return fig


def show(fig, height=340, key=None, legend=None, **kw):
    style(fig, height, legend=legend, **kw)
    st.plotly_chart(fig, width="stretch", key=key, config={"displaylogo": False, "modeBarButtonsToRemove": ["lasso2d", "select2d"]})


def line(df, x, y, title, ytitle=None, height=320, color=None, key=None, fill=False):
    fig = px.line(df, x=x, y=y, color=color, markers=len(df) <= 60, title=title)
    fig.update_traces(line=dict(width=2.6), marker=dict(size=7))
    if fill and color is None:
        fig.update_traces(fill="tozeroy", fillcolor="rgba(99,102,241,.12)")
    fig.update_layout(yaxis_title=ytitle, xaxis_title=None)
    show(fig, height, key)


def bar(df, x, y, title, ytitle=None, height=320, color=None, horizontal=False, fmt=None, key=None,
        order=None, barmode="group", single_color=PRIMARY):
    d = df.copy()
    if order is not None:
        d[x] = pd.Categorical(d[x], order, ordered=True)
        d = d.sort_values(x)
    if horizontal:
        d = d.sort_values(y)
        fig = px.bar(d, x=y, y=x, orientation="h", color=color, title=title, barmode=barmode)
    else:
        fig = px.bar(d, x=x, y=y, color=color, title=title, barmode=barmode)
    if color is None:
        fig.update_traces(marker_color=single_color)
    if fmt:
        fig.update_traces(texttemplate="%{" + ("x" if horizontal else "y") + ":" + fmt + "}", textposition="outside", cliponaxis=False)
    if horizontal:
        fig.update_layout(xaxis_title=ytitle, yaxis_title=None)
    else:
        fig.update_layout(yaxis_title=ytitle, xaxis_title=None)
    show(fig, height, key, grid_y=not horizontal)


def donut(df, names, values, title, height=320, key=None):
    fig = px.pie(df, names=names, values=values, hole=0.62, title=title, color_discrete_sequence=COLORWAY)
    fig.update_traces(textinfo="percent", textfont_size=12, marker=dict(line=dict(color=pal()["card"], width=2)))
    fig.update_layout(margin=dict(l=10, r=10, t=46, b=46))
    show(fig, height, key, legend=dict(orientation="h", x=0.5, xanchor="center", y=-0.08, yanchor="top"))


def histogram(series, title, nbins=60, xtitle=ER_LABEL, height=320, key=None):
    fig = px.histogram(series.to_frame(), x=series.name, nbins=nbins, title=title)
    fig.update_traces(marker_color=PRIMARY, marker_line_width=0, opacity=.9)
    fig.update_layout(xaxis_title=xtitle, yaxis_title="Posts", bargap=0.04)
    show(fig, height, key)


def heatmap(pivot, title, height=380, key=None, xtitle=None, ytitle=None, fmt=".3f", text=True):
    p = pal()
    scale = [[0, p["heat"][0]], [.35, p["heat"][1]], [.7, p["heat"][2]], [1, p["heat"][3]]]
    fig = px.imshow(pivot, text_auto=fmt if text else False, aspect="auto", color_continuous_scale=scale, title=title)
    fig.update_traces(hovertemplate="%{y} · %{x}<br>Median engagement rate: %{z:.4f}<extra></extra>")
    fig.update_layout(xaxis_title=xtitle, yaxis_title=ytitle, coloraxis_colorbar=dict(title="Median", thickness=12))
    fig.update_xaxes(side="bottom")
    show(fig, height, key, grid_y=False)
