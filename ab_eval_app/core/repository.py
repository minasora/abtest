"""Repository layer abstracting data access across dummy and BigQuery modes."""

from __future__ import annotations

from typing import List

import pandas as pd

from . import dummy_generator
from .bigquery_client import query_df
from .config import AppMode, load_app_config

try:  # Streamlit optional for unit tests.
    import streamlit as st
except ModuleNotFoundError:  # pragma: no cover - executed only outside Streamlit.
    st = None  # type: ignore


def _cache_data(**kwargs):  # pragma: no cover - trivial wrapper.
    if st is None or not hasattr(st, "cache_data"):
        def wrapper(func):
            return func
        return wrapper
    return st.cache_data(**kwargs)  # type: ignore[no-any-return]


def list_base_dates() -> List[str]:
    """Return available base dates for the selected mode."""

    config = load_app_config()
    if config.mode is AppMode.DUMMY:
        return dummy_generator.list_base_dates()
    return _list_base_dates_bigquery()


@_cache_data(show_spinner=False, ttl=600)
def _list_base_dates_bigquery() -> List[str]:
    config = load_app_config()
    if config.bigquery is None:
        return []
    table = config.bigquery.scoring_table
    sql = f"SELECT DISTINCT base_date FROM `{table}` ORDER BY base_date"
    df = query_df(config, sql)
    return sorted(df["base_date"].astype(str).tolist())


def load_scoring_by_date(base_date: str) -> pd.DataFrame:
    """Fetch scoring records for a specific base date."""

    config = load_app_config()
    if config.mode is AppMode.DUMMY:
        return dummy_generator.generate_dummy_scoring(base_date)
    return _load_scoring_bigquery(base_date)


@_cache_data(show_spinner=True, ttl=600)
def _load_scoring_bigquery(base_date: str) -> pd.DataFrame:
    config = load_app_config()
    if config.bigquery is None:
        return pd.DataFrame()
    table = config.bigquery.scoring_table
    sql = f"SELECT * FROM `{table}` WHERE base_date = @base_date"
    df = query_df(config, sql, params={"base_date": base_date})
    return df


__all__ = ["list_base_dates", "load_scoring_by_date"]
