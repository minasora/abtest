"""Reusable Altair charts for the Streamlit UI."""

from __future__ import annotations

import pandas as pd

import altair as alt


def delta_p10_histogram(
    diff_df: pd.DataFrame,
    field: str = "dp10",
    title: str = "ΔP@10 distribution",
) -> alt.Chart:
    """Build a histogram of per-user ΔP@10 using Altair binning."""

    data = diff_df[[field]].dropna() if field in diff_df else pd.DataFrame(columns=[field])
    if data.empty:
        data = pd.DataFrame({field: [0.0]})
    base = alt.Chart(data, title=title)
    bars = base.mark_bar(opacity=0.75).encode(
        x=alt.X(field, bin=alt.Bin(maxbins=40), title="ΔP@10"),
        y=alt.Y("count()", title="Users"),
        tooltip=[alt.Tooltip("count()", title="Users"), alt.Tooltip(field, bin=True)],
    )
    zero_rule = alt.Chart(pd.DataFrame({field: [0]})).mark_rule(color="#555", strokeDash=[4, 4]).encode(
        x=f"{field}:Q"
    )
    return (bars + zero_rule).properties(width=520, height=320)


__all__ = ["delta_p10_histogram"]
