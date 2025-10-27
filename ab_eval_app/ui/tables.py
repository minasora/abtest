"""Tabular presentation helpers for Streamlit pages."""

from __future__ import annotations

import io
from typing import Iterable

import pandas as pd
import streamlit as st

PRECISION_DISPLAY_COLS = [
    "jobseerk_id",
    "p3_A",
    "p3_B",
    "dp3",
    "p5_A",
    "p5_B",
    "dp5",
    "p10_A",
    "p10_B",
    "dp10",
]


def render_diff_table(
    title: str,
    diff_df: pd.DataFrame,
    limit: int = 50,
    key_suffix: str = "",
    columns: Iterable[str] = PRECISION_DISPLAY_COLS,
) -> None:
    """Render a precision delta table with optional CSV export."""

    st.subheader(title)
    if diff_df.empty:
        st.info("No users match the current filters.")
        return
    subset = diff_df[list(columns)].head(limit)
    styled = subset.style.format(precision=3)
    st.dataframe(styled, use_container_width=True, hide_index=True)

    csv_buffer = io.StringIO()
    diff_df[list(columns)].to_csv(csv_buffer, index=False)
    st.download_button(
        label="Download CSV",
        data=csv_buffer.getvalue(),
        file_name=f"{(key_suffix or title).lower().replace(' ', '_')}.csv",
        mime="text/csv",
        key=f"download_{key_suffix or title.lower().replace(' ', '_')}"
    )


def render_full_diff_download(diff_df: pd.DataFrame) -> None:
    """Expose a download button for the complete diff table."""

    if diff_df.empty:
        return
    csv_buffer = io.StringIO()
    diff_df.to_csv(csv_buffer, index=False)
    st.download_button(
        label="Download complete per-user deltas",
        data=csv_buffer.getvalue(),
        file_name="per_user_deltas.csv",
        mime="text/csv",
        key="download_full_diff",
    )


def render_kpi_metrics(aggregates: dict[str, float]) -> None:
    """Display KPI cards for mean precision@K values."""

    cols = st.columns(3)
    with cols[0]:
        st.metric("Mean P@3", f"{aggregates.get('mean_p3_B', 0.0):.3f}", f"{aggregates.get('mean_dp3', 0.0):+.3f}")
    with cols[1]:
        st.metric("Mean P@5", f"{aggregates.get('mean_p5_B', 0.0):.3f}", f"{aggregates.get('mean_dp5', 0.0):+.3f}")
    with cols[2]:
        st.metric("Mean P@10", f"{aggregates.get('mean_p10_B', 0.0):.3f}", f"{aggregates.get('mean_dp10', 0.0):+.3f}")


__all__ = ["render_diff_table", "render_full_diff_download", "render_kpi_metrics"]
