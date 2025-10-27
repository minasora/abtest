"""Tests for core.metrics."""

from __future__ import annotations

import pandas as pd

from core.metrics import aggregate_means, diff_per_user, per_user_p_at_k


def test_per_user_precision_fixed_denominator() -> None:
    df = pd.DataFrame(
        {
            "jobseerk_id": ["u1", "u1"],
            "score": [0.9, 0.1],
            "label": [1, 0],
        }
    )
    result = per_user_p_at_k(df, label_col="label", score_col="score", ks=(3,))
    assert result.loc[0, "p3"] == 1 / 3


def test_diff_per_user_handles_missing_users() -> None:
    df = pd.DataFrame(
        {
            "base_date": ["a", "b"],
            "jobseerk_id": ["user_a", "user_b"],
            "score": [0.9, 0.8],
            "label": [1, 1],
        }
    )
    diff_df, metrics_a, metrics_b = diff_per_user(
        df, date_a="a", date_b="b", label_col="label", score_col="score", ks=(3,)
    )
    assert {"user_a", "user_b"} == set(diff_df["jobseerk_id"])  # outer join
    assert metrics_a.loc[0, "p3"] == 1 / 3
    assert metrics_b.loc[0, "p3"] == 1 / 3


def test_aggregate_means_basic() -> None:
    diff_df = pd.DataFrame(
        {
            "jobseerk_id": ["u1", "u2"],
            "p10_A": [0.1, 0.2],
            "p10_B": [0.2, 0.3],
            "dp10": [0.1, 0.1],
        }
    )
    means = aggregate_means(diff_df, ks=(10,))
    assert means["mean_p10_A"] == 0.15
    assert means["mean_dp10"] == 0.1
