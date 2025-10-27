"""Metric computations for A/B precision analysis."""

from __future__ import annotations

from typing import Iterable, Sequence, Tuple

import numpy as np
import pandas as pd

from .models import DiffRow, PerUserPk

USER_COL = "jobseerk_id"


def per_user_p_at_k(
    df: pd.DataFrame,
    label_col: str,
    score_col: str,
    ks: Sequence[int] = (3, 5, 10),
) -> pd.DataFrame:
    """Compute fixed-denominator precision@K for each user.

    Precision@K counts the number of positive labels in the top-K items sorted by
    descending score, divided by K (even when users have <K items available).

    Returns
    -------
    DataFrame
        Columns: USER_COL and p{K} columns for each requested k.

    Examples
    --------
    >>> df = pd.DataFrame(
    ...     {
    ...         "jobseerk_id": ["u1", "u1", "u1", "u2"],
    ...         "score": [0.9, 0.8, 0.1, 0.5],
    ...         "label": [1, 0, 1, 1],
    ...     }
    ... )
    >>> per_user_p_at_k(df, "label", "score", ks=(2, 3))["p2"].tolist()
    [0.5, 0.5]
    """

    if df.empty:
        columns = [USER_COL] + [f"p{k}" for k in ks]
        return pd.DataFrame(columns=columns)

    df = df[[USER_COL, label_col, score_col]].copy()
    df = df.sort_values([USER_COL, score_col], ascending=[True, False])

    records = []
    for user_id, group in df.groupby(USER_COL):
        labels = group[label_col].to_numpy(dtype=float)
        metrics = {USER_COL: user_id}
        for k in ks:
            top_k = labels[:k]
            precision = float(np.sum(top_k)) / float(k)
            metrics[f"p{k}"] = precision
        records.append(metrics)
    result = pd.DataFrame.from_records(records)
    return result.sort_values(USER_COL).reset_index(drop=True)


def diff_per_user(
    df: pd.DataFrame,
    date_a: str,
    date_b: str,
    label_col: str,
    score_col: str,
    ks: Sequence[int] = (3, 5, 10),
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Return per-user precision metrics for baseline and challenger plus their deltas."""

    df_a = df[df["base_date"] == date_a]
    df_b = df[df["base_date"] == date_b]
    metrics_a = per_user_p_at_k(df_a, label_col, score_col, ks)
    metrics_b = per_user_p_at_k(df_b, label_col, score_col, ks)

    if metrics_a.empty and metrics_b.empty:
        empty_cols = [USER_COL] + [f"p{k}_{s}" for s in ("A", "B") for k in ks]
        empty_cols += [f"dp{k}" for k in ks]
        return (
            pd.DataFrame(columns=empty_cols),
            metrics_a,
            metrics_b,
        )

    renamed_a = metrics_a.rename(columns={f"p{k}": f"p{k}_A" for k in ks})
    renamed_b = metrics_b.rename(columns={f"p{k}": f"p{k}_B" for k in ks})

    merged = pd.merge(renamed_a, renamed_b, on=USER_COL, how="outer").fillna(0.0)
    for k in ks:
        merged[f"dp{k}"] = merged[f"p{k}_B"] - merged[f"p{k}_A"]

    ordered_cols = [USER_COL]
    for k in ks:
        ordered_cols.extend([f"p{k}_A", f"p{k}_B", f"dp{k}"])
    merged = merged[ordered_cols].sort_values(USER_COL).reset_index(drop=True)
    return merged, metrics_a, metrics_b


def aggregate_means(diff_df: pd.DataFrame, ks: Iterable[int] = (3, 5, 10)) -> dict[str, float]:
    """Compute overall mean precision for each cohort and K."""

    means: dict[str, float] = {}
    for k in ks:
        means[f"mean_p{k}_A"] = float(diff_df[f"p{k}_A"].mean()) if not diff_df.empty else 0.0
        means[f"mean_p{k}_B"] = float(diff_df[f"p{k}_B"].mean()) if not diff_df.empty else 0.0
        means[f"mean_dp{k}"] = float(diff_df[f"dp{k}"].mean()) if not diff_df.empty else 0.0
    return means


__all__ = [
    "aggregate_means",
    "diff_per_user",
    "per_user_p_at_k",
]
