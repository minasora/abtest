"""Tests for selectors utilities."""

from __future__ import annotations

import pandas as pd

from core.selectors import improved_and_worsened, topk_for_user


def test_topk_for_user_orders_by_score_and_rank() -> None:
    df = pd.DataFrame(
        {
            "jobseerk_id": ["u1", "u1", "u1"],
            "job_id": ["j1", "j2", "j3"],
            "title": ["A", "B", "C"],
            "company": ["X", "Y", "Z"],
            "score": [0.2, 0.9, 0.5],
            "label": [0, 1, 1],
        }
    )
    items = topk_for_user(df, "u1", score_col="score", label_col="label", k=2)
    assert [item.job_id for item in items] == ["j2", "j3"]
    assert [item.rank for item in items] == [1, 2]
    assert items[0].label == 1


def test_improved_and_worsened_threshold_strict() -> None:
    diff_df = pd.DataFrame(
        {
            "jobseerk_id": ["u1", "u2", "u3"],
            "dp10": [0.2, -0.3, 0.05],
        }
    )
    improved, worsened = improved_and_worsened(diff_df, threshold=0.0)
    assert set(improved["jobseerk_id"]) == {"u1"}
    assert set(worsened["jobseerk_id"]) == {"u2"}
