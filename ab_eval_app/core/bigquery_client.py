"""BigQuery client factory and query helpers with caching."""

from __future__ import annotations

import json
from functools import lru_cache
from typing import Mapping, Optional, Tuple

import pandas as pd

from .config import AppConfig, AppMode, BigQuerySettings

try:  # BigQuery SDK is optional during local dummy development.
    from google.cloud import bigquery
    from google.oauth2 import service_account
except ModuleNotFoundError:  # pragma: no cover - surfaced when library missing.
    bigquery = None
    service_account = None

try:  # Streamlit is optional during tests.
    import streamlit as st
except ModuleNotFoundError:  # pragma: no cover - exercised only outside Streamlit.
    st = None  # type: ignore

_DEFAULT_QUERY_TTL = 600


def _cache_decorator(**kwargs):  # pragma: no cover - small wrapper.
    if st is None or not hasattr(st, "cache_data"):
        def wrapper(func):
            return func
        return wrapper
    return st.cache_data(**kwargs)  # type: ignore[no-any-return]


@lru_cache(maxsize=1)
def _client_from_parts(
    project: str,
    location: Optional[str],
    credentials_payload: Optional[str],
) -> "bigquery.Client":
    if bigquery is None:
        raise RuntimeError(
            "google-cloud-bigquery is not installed. Install it to enable BIGQUERY mode."
        )
    credentials_obj = None
    if credentials_payload:
        if service_account is None:
            raise RuntimeError(
                "google.oauth2 service_account is required for explicit credentials."
            )
        info = json.loads(credentials_payload)
        credentials_obj = service_account.Credentials.from_service_account_info(info)
    return bigquery.Client(project=project, credentials=credentials_obj, location=location)


def get_client(config: AppConfig) -> "bigquery.Client":
    if config.mode is not AppMode.BIGQUERY or not config.bigquery:
        raise RuntimeError("BigQuery client requested while not in BIGQUERY mode.")
    settings = config.bigquery
    payload = _serialize_credentials(settings)
    return _client_from_parts(settings.project, settings.location, payload)


def query_df(
    config: AppConfig,
    sql: str,
    params: Optional[Mapping[str, object]] = None,
) -> pd.DataFrame:
    """Execute a SQL query and return a pandas DataFrame."""

    if config.mode is not AppMode.BIGQUERY or not config.bigquery:
        raise RuntimeError("query_df called outside of BIGQUERY mode.")

    settings = config.bigquery
    payload = _serialize_credentials(settings)
    params_tuple = _normalize_params(params)
    df = _run_query_cached(sql, params_tuple, settings.project, settings.location or "", payload)
    return df.copy(deep=True)


@_cache_decorator(ttl=_DEFAULT_QUERY_TTL, show_spinner=False)
def _run_query_cached(
    sql: str,
    params_tuple: Tuple[Tuple[str, object], ...],
    project: str,
    location: str,
    credentials_payload: str,
) -> pd.DataFrame:
    client = _client_from_parts(project, location or None, credentials_payload or None)
    job_config = _build_job_config(params_tuple)
    query_job = client.query(sql, job_config=job_config)
    result = query_job.result()
    return result.to_dataframe(create_bqstorage_client=False)


def _build_job_config(params_tuple: Tuple[Tuple[str, object], ...]) -> Optional["bigquery.QueryJobConfig"]:
    if not params_tuple:
        return None
    if bigquery is None:
        raise RuntimeError("google-cloud-bigquery is required for parameterised queries.")
    query_params = []
    for name, value in params_tuple:
        query_params.append(
            bigquery.ScalarQueryParameter(name, _infer_bq_type(value), value)
        )
    return bigquery.QueryJobConfig(query_parameters=query_params)


def _normalize_params(params: Optional[Mapping[str, object]]) -> Tuple[Tuple[str, object], ...]:
    if not params:
        return tuple()
    return tuple(sorted((str(k), v) for k, v in params.items()))


def _serialize_credentials(settings: BigQuerySettings) -> Optional[str]:
    if not settings.credentials:
        return None
    if isinstance(settings.credentials, str):
        return settings.credentials
    return json.dumps(settings.credentials, sort_keys=True)


def _infer_bq_type(value: object) -> str:
    if isinstance(value, bool):
        return "BOOL"
    if isinstance(value, int):
        return "INT64"
    if isinstance(value, float):
        return "FLOAT64"
    return "STRING"


__all__ = ["get_client", "query_df"]
