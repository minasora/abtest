"""Service layer orchestrating repository loads and metric computation."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict

import pandas as pd

from .metrics import aggregate_means, diff_per_user
from .repository import load_scoring_by_date

try:  # Streamlit optional during tests.
    import streamlit as st
except ModuleNotFoundError:  # pragma: no cover - executed only outside Streamlit.
    st = None  # type: ignore


@dataclass(frozen=True)
class ABRunData:
    """Bundle of data and metrics for a baseline vs challenger comparison."""

    baseline_date: str
    challenger_date: str
    label_col: str
    score_col: str
    df_all: pd.DataFrame
    baseline_df: pd.DataFrame
    challenger_df: pd.DataFrame
    diff_df: pd.DataFrame
    metrics_a: pd.DataFrame
    metrics_b: pd.DataFrame
    aggregates: Dict[str, float]


def _cache_data(**kwargs):  # pragma: no cover - trivial wrapper for optional Streamlit.
    if st is None or not hasattr(st, "cache_data"):
        def wrapper(func):
            return func
        return wrapper
    return st.cache_data(**kwargs)  # type: ignore[no-any-return]


@_cache_data(show_spinner=True, ttl=180)
def fetch_ab_run(
    baseline_date: str,
    challenger_date: str,
    label_col: str,
    score_col: str,
) -> ABRunData:
    """Load data and compute metrics for the requested comparison."""

    if baseline_date == challenger_date:
        raise ValueError("Baseline and challenger dates must differ.")

    df_baseline = load_scoring_by_date(baseline_date)
    df_challenger = load_scoring_by_date(challenger_date)
    df_all = pd.concat([df_baseline, df_challenger], ignore_index=True, copy=False)

    diff_df, metrics_a, metrics_b = diff_per_user(
        df_all,
        date_a=baseline_date,
        date_b=challenger_date,
        label_col=label_col,
        score_col=score_col,
    )
    aggregates = aggregate_means(diff_df)

    return ABRunData(
        baseline_date=baseline_date,
        challenger_date=challenger_date,
        label_col=label_col,
        score_col=score_col,
        df_all=df_all,
        baseline_df=df_baseline,
        challenger_df=df_challenger,
        diff_df=diff_df,
        metrics_a=metrics_a,
        metrics_b=metrics_b,
        aggregates=aggregates,
    )


__all__ = ["ABRunData", "fetch_ab_run"]
