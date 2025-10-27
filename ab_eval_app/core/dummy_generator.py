"""Deterministic dummy data generation for local development."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from typing import List

import numpy as np
import pandas as pd

from .models import ScoringRow

BASE_DATES: tuple[str, str] = ("2025-10-20", "2025-10-27")
USER_COUNT = 60
MIN_JOBS_PER_USER = 20
MAX_JOBS_PER_USER = 40
_COMPANIES = [
    "Acme Corp",
    "Globex",
    "Initech",
    "Umbra Labs",
    "Soylent",
    "Vehement Capital",
    "Wonka Industries",
]
_TITLES = [
    "Data Scientist",
    "Backend Engineer",
    "Product Manager",
    "UX Researcher",
    "Site Reliability Engineer",
    "Platform Engineer",
    "Fullstack Developer",
]


@dataclass(frozen=True)
class DummySpec:
    """Encapsulates generation hyperparameters for a base date."""

    base_date: str
    score_shift: float
    click_bias: float


_DUMMY_SPECS: dict[str, DummySpec] = {
    BASE_DATES[0]: DummySpec(BASE_DATES[0], score_shift=0.0, click_bias=0.0),
    BASE_DATES[1]: DummySpec(BASE_DATES[1], score_shift=0.05, click_bias=0.03),
}


def list_base_dates() -> List[str]:
    """Return available base dates for dummy data."""

    return list(BASE_DATES)


def _seed(*parts: str) -> int:
    """Build a stable seed from multiple strings."""

    digest = hashlib.sha256("|".join(parts).encode("utf-8")).digest()
    return int.from_bytes(digest[:8], "big", signed=False)


def _rng_for(*parts: str) -> np.random.Generator:
    return np.random.default_rng(_seed(*parts))


def generate_dummy_scoring(base_date: str) -> pd.DataFrame:
    """Generate a deterministic scoring dataset for the given base date."""

    spec = _DUMMY_SPECS.get(base_date)
    if spec is None:
        spec = DummySpec(base_date=base_date, score_shift=0.0, click_bias=0.0)
    rng = _rng_for(spec.base_date)
    rows: List[ScoringRow] = []

    user_ids = [f"user_{idx:03d}" for idx in range(USER_COUNT)]
    for user_id in user_ids:
        job_count = int(rng.integers(MIN_JOBS_PER_USER, MAX_JOBS_PER_USER + 1))
        user_rng = _rng_for(spec.base_date, user_id)
        for job_rank in range(job_count):
            job_id = f"job_{user_id}_{job_rank:03d}"
            title = _TITLES[user_rng.integers(0, len(_TITLES))]
            company = _COMPANIES[user_rng.integers(0, len(_COMPANIES))]
            base_score = float(user_rng.uniform(0.1, 0.95))
            noise = float(user_rng.normal(0.0, 0.05))
            score_multi = _clip(base_score + noise + spec.score_shift)
            send_to_click = _clip(score_multi - 0.05 + float(user_rng.normal(0.0, 0.03)))
            click_to_apply = _clip(score_multi - 0.1 + float(user_rng.normal(0.0, 0.04)))
            apply_to_pc = _clip(score_multi - 0.15 + float(user_rng.normal(0.0, 0.04)))
            click_label = int(user_rng.uniform() < _clip(score_multi + spec.click_bias))
            apply_label = int(click_label and user_rng.uniform() < _clip(click_to_apply))
            pc_label = int(apply_label and user_rng.uniform() < _clip(apply_to_pc))
            sent_status = int(user_rng.integers(0, 2))
            rows.append(
                ScoringRow(
                    base_date=spec.base_date,
                    jobseerk_id=user_id,
                    job_id=job_id,
                    sent_status=sent_status,
                    click_f=click_label,
                    apply_f=apply_label,
                    pc_f=pc_label,
                    pred_multi=score_multi,
                    pred_send_to_click=send_to_click,
                    pred_click_to_apply=click_to_apply,
                    pred_apply_to_pc=apply_to_pc,
                    title=title,
                    company=company,
                )
            )
    return pd.DataFrame.from_records(rows)


def _clip(value: float, lower: float = 0.0, upper: float = 1.0) -> float:
    return max(lower, min(upper, value))


__all__ = ["generate_dummy_scoring", "list_base_dates", "BASE_DATES"]
