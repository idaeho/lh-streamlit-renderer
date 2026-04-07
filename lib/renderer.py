import pandas as pd
import plotly.express as px
import streamlit as st

_AGG = {
    "sum": "sum",
    "avg": "mean",
    "count": "count",
    "min": "min",
    "max": "max",
}

def _aggregate(df: pd.DataFrame, spec: dict) -> pd.DataFrame:
    x_field = spec["x"]["field"]
    y_field = spec.get("y", {}).get("field")
    agg = spec.get("y", {}).get("agg", "sum")

    if spec.get("timeGrain") and pd.api.types.is_datetime64_any_dtype(df[x_field]):
        rule = {"day":"D","week":"W","month":"MS","year":"YS"}[spec["timeGrain"]]
        g = df.set_index(x_field).resample(rule)[y_field].agg(_AGG[agg]).reset_index()
        return g

    if y_field is None:
        return df.groupby(x_field).size().reset_index(name="count")
    g = df.groupby(x_field)[y_field].agg(_AGG[agg]).reset_index()
    if spec.get("topN"):
        g = g.sort_values(y_field, ascending=False).head(int(spec["topN"]))
    return g

def render_chart(df: pd.DataFrame, spec: dict):
    g = _aggregate(df, spec)
    x = spec["x"]["field"]
    y = spec.get("y", {}).get("field") or "count"
    title = spec.get("title", "")
    t = spec["type"]
    if t == "bar":
        fig = px.bar(g, x=x, y=y, title=title)
    elif t == "pie":
        fig = px.pie(g, names=x, values=y, title=title)
    elif t == "line":
        fig = px.line(g, x=x, y=y, title=title, markers=True)
    elif t == "area":
        fig = px.area(g, x=x, y=y, title=title)
    elif t == "scatter":
        fig = px.scatter(g, x=x, y=y, title=title)
    else:
        raise ValueError(f"unsupported chart type: {t}")
    fig.update_layout(margin=dict(l=20, r=20, t=50, b=20))
    return fig

def render_kpi_row(kpis: list):
    cols = st.columns(len(kpis))
    for col, k in zip(cols, kpis):
        delta = k.get("delta")
        col.metric(k["label"], k["value"], delta=delta if delta is not None else None)
