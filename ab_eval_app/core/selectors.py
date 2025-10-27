"""Selector utilities for slicing A/B evaluation data."""

from __future__ import annotations

from typing import List, Tuple

import pandas as pd

from .models import DiffRow, TopKItem

USER_COL = "jobseerk_id"


def topk_for_user(
    df: pd.DataFrame,
    user_id: str,
    score_col: str,
    label_col: str,
    k: int = 10,
) -> List[TopKItem]:
    """Return the top-K scored items for a given user."""

    user_rows = df[df[USER_COL] == user_id]
    if user_rows.empty:
        return []
    sorted_rows = user_rows.sort_values(score_col, ascending=False).head(k)
    items: List[TopKItem] = []
    for offset, (_, row) in enumerate(sorted_rows.iterrows(), start=1):
        items.append(
            TopKItem(
                job_id=str(row.get("job_id", "")),
                title=str(row.get("title", "Unknown Role")),
                company=str(row.get("company", "Company")),
                score=float(row.get(score_col, 0.0)),
                label=int(row.get(label_col, 0)),
                rank=offset,
            )
        )
    return items


def improved_and_worsened(
    diff_df: pd.DataFrame,
    threshold: float,
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Split users into improved vs worsened cohorts based on ΔP@10 threshold."""

    if diff_df.empty:
        empty = diff_df.copy()
        return empty, empty
    improved = diff_df[diff_df["dp10"] > threshold].sort_values("dp10", ascending=False)
    worsened = diff_df[diff_df["dp10"] < threshold].sort_values("dp10", ascending=True)
    return improved, worsened


def as_diff_rows(diff_df: pd.DataFrame) -> List[DiffRow]:
    """Convert a DataFrame of per-user deltas into typed rows."""

    records: List[DiffRow] = []
    for _, row in diff_df.iterrows():
        records.append(
            DiffRow(
                jobseerk_id=str(row[USER_COL]),
                p3_A=float(row.get("p3_A", 0.0)),
                p3_B=float(row.get("p3_B", 0.0)),
                dp3=float(row.get("dp3", 0.0)),
                p5_A=float(row.get("p5_A", 0.0)),
                p5_B=float(row.get("p5_B", 0.0)),
                dp5=float(row.get("dp5", 0.0)),
                p10_A=float(row.get("p10_A", 0.0)),
                p10_B=float(row.get("p10_B", 0.0)),
                dp10=float(row.get("dp10", 0.0)),
            )
        )
    return records


__all__ = ["improved_and_worsened", "topk_for_user", "as_diff_rows"]
