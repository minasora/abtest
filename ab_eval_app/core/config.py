"""Application-wide configuration helpers for the A/B evaluator."""

from __future__ import annotations

import json
import logging
import os
from dataclasses import dataclass
from enum import Enum
from functools import lru_cache
from typing import Any, Mapping, Optional

try:  # Streamlit is optional during unit tests.
    import streamlit as st
except ModuleNotFoundError:  # pragma: no cover - exercised only outside Streamlit.
    st = None  # type: ignore


logger = logging.getLogger(__name__)


class ConfigError(RuntimeError):
    """Raised when configuration is invalid or incomplete."""


class AppMode(str, Enum):
    """Runtime mode for the application."""

    DUMMY = "DUMMY"
    BIGQUERY = "BIGQUERY"


@dataclass(frozen=True)
class BigQuerySettings:
    """Configuration required to talk to BigQuery."""

    project: str
    scoring_table: str
    location: Optional[str] = None
    credentials: Optional[Mapping[str, Any]] = None


@dataclass(frozen=True)
class AppConfig:
    """Top-level configuration shared across pages."""

    mode: AppMode
    default_base_dates: tuple[str, str]
    default_label: str
    default_score: str
    bigquery: Optional[BigQuerySettings]


DEFAULT_BASE_DATES: tuple[str, str] = ("2025-10-20", "2025-10-27")
DEFAULT_LABEL = "click_f"
DEFAULT_SCORE = "pred_multi"
MODE_ENV_VAR = "APP_MODE"


def _secrets() -> Mapping[str, Any]:
    """Fetch Streamlit secrets if available, otherwise return an empty mapping."""

    if st is None:
        return {}
    try:
        secrets_obj = st.secrets
    except Exception:
        logger.debug("Unable to read Streamlit secrets; continuing with defaults.", exc_info=True)
        return {}
    if secrets_obj is None:
        return {}
    try:
        return dict(secrets_obj)
    except Exception:
        logger.debug("Unable to coerce Streamlit secrets to dict; continuing with defaults.", exc_info=True)
        return {}

def _read_mode(secrets: Mapping[str, Any]) -> AppMode:
    """Resolve the application mode from env vars or secrets."""

    raw_mode = os.getenv(MODE_ENV_VAR)
    if not raw_mode:
        raw_mode = secrets.get("app", {}).get("mode", AppMode.DUMMY.value)  # type: ignore[index]
    normalized = str(raw_mode).upper()
    try:
        return AppMode(normalized)
    except ValueError as exc:  # pragma: no cover - configuration error surface.
        raise ConfigError(f"Unknown APP_MODE '{raw_mode}'. Expected DUMMY or BIGQUERY.") from exc


def _read_bigquery_settings(secrets: Mapping[str, Any]) -> Optional[BigQuerySettings]:
    app_secrets = secrets.get("app", {})  # type: ignore[index]
    scoring_table = app_secrets.get("scoring_table")
    gcp_secrets = secrets.get("gcp", {})  # type: ignore[index]
    project = gcp_secrets.get("project_id")
    if not project or not scoring_table:
        return None
    location = gcp_secrets.get("location")
    credentials = _collect_credentials(gcp_secrets)
    return BigQuerySettings(
        project=str(project),
        scoring_table=str(scoring_table),
        location=str(location) if location else None,
        credentials=credentials,
    )


def _collect_credentials(gcp_secrets: Mapping[str, Any]) -> Optional[Mapping[str, Any]]:
    """Collect service account credentials if provided in secrets."""

    if "service_account" in gcp_secrets:
        value = gcp_secrets["service_account"]
        if isinstance(value, str):
            return json.loads(value)
        if isinstance(value, Mapping):
            return value  # type: ignore[return-value]
    # Flattened fields: assume entire section is the service account JSON.
    known_keys = {"type", "project_id", "private_key_id", "private_key", "client_email"}
    if known_keys.issubset({str(k) for k in gcp_secrets.keys()}):
        return {str(k): gcp_secrets[k] for k in gcp_secrets}
    return None


@lru_cache(maxsize=1)
def load_app_config() -> AppConfig:
    """Load and cache the application configuration."""

    secrets = _secrets()
    mode = _read_mode(secrets)
    bigquery = _read_bigquery_settings(secrets) if mode is AppMode.BIGQUERY else None
    fallback_reason: Optional[str] = None
    if mode is AppMode.BIGQUERY and bigquery is None:
        fallback_reason = (
            "APP_MODE is BIGQUERY but required Streamlit secrets are missing. Falling back to DUMMY mode."
        )
        logger.warning(fallback_reason)
        mode = AppMode.DUMMY

    default_dates = tuple(secrets.get("app", {}).get("default_base_dates", DEFAULT_BASE_DATES))  # type: ignore[assignment,index]
    if len(default_dates) != 2:
        default_dates = DEFAULT_BASE_DATES
    default_label = str(secrets.get("app", {}).get("default_label", DEFAULT_LABEL))  # type: ignore[index]
    default_score = str(secrets.get("app", {}).get("default_score", DEFAULT_SCORE))  # type: ignore[index]

    config = AppConfig(
        mode=mode,
        default_base_dates=(str(default_dates[0]), str(default_dates[1])),
        default_label=default_label,
        default_score=default_score,
        bigquery=bigquery,
    )

    if fallback_reason and st is not None:
        try:
            st.warning(fallback_reason)
        except Exception:  # pragma: no cover - Streamlit not ready for warnings.
            logger.debug("Unable to emit fallback warning via Streamlit.", exc_info=True)

    return config


__all__ = [
    "AppConfig",
    "AppMode",
    "BigQuerySettings",
    "ConfigError",
    "load_app_config",
]



