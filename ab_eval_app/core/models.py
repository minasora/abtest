"""Shared domain models for the A/B evaluator."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal, TypedDict


LabelName = Literal["click_f", "apply_f", "pc_f"]
ScoreName = Literal[
    "pred_multi",
    "pred_send_to_click",
    "pred_click_to_apply",
    "pred_apply_to_pc",
]


class ScoringRow(TypedDict, total=False):
    """Typed representation of a single scoring_log row."""

    base_date: str
    jobseerk_id: str
    job_id: str
    sent_status: int
    click_f: int
    apply_f: int
    pc_f: int
    pred_multi: float
    pred_send_to_click: float
    pred_click_to_apply: float
    pred_apply_to_pc: float
    title: str
    company: str


@dataclass(frozen=True)
class TopKItem:
    """Renderable item for the user drilldown cards."""

    job_id: str
    title: str
    company: str
    score: float
    label: int
    rank: int


@dataclass(frozen=True)
class PerUserPk:
    """Per-user precision@K metrics."""

    jobseerk_id: str
    p3: float
    p5: float
    p10: float


@dataclass(frozen=True)
class DiffRow:
    """Combined per-user metrics for baseline vs challenger."""

    jobseerk_id: str
    p3_A: float
    p3_B: float
    dp3: float
    p5_A: float
    p5_B: float
    dp5: float
    p10_A: float
    p10_B: float
    dp10: float


__all__ = [
    "DiffRow",
    "LabelName",
    "PerUserPk",
    "ScoreName",
    "ScoringRow",
    "TopKItem",
]
