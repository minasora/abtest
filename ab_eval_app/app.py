"""Streamlit multipage entrypoint for the A/B evaluator."""

from __future__ import annotations

import streamlit as st

from core.config import AppConfig, AppMode, load_app_config


def _init_session_state(config: AppConfig) -> None:
    """Prime Streamlit session state with shared defaults."""
    if "app_config" not in st.session_state:
        st.session_state["app_config"] = config
    st.session_state.setdefault("selected_label", config.default_label)
    st.session_state.setdefault("selected_score", config.default_score)
    st.session_state.setdefault("baseline_date", config.default_base_dates[0])
    st.session_state.setdefault("challenger_date", config.default_base_dates[1])
    st.session_state.setdefault("delta_threshold", 0.0)


def main() -> None:
    """Configure the Streamlit app shell and shared sidebar."""
    st.set_page_config(
        page_title="A/B Precision Evaluator",
        layout="wide",
        page_icon=":bar_chart:",
    )

    config = load_app_config()
    _init_session_state(config)

    st.sidebar.title("A/B Precision Evaluator")
    st.sidebar.caption(
        "Compare precision@K for two scoring runs and drill into user- and job-level changes."
    )
    st.sidebar.write(f"Mode: {config.mode.value}")
    if config.mode is AppMode.BIGQUERY:
        st.sidebar.success(
            "Running against BigQuery. Update `.streamlit/secrets.toml` to change project/table."
        )
    else:
        st.sidebar.info(
            "Running with built-in dummy data. Set `APP_MODE=BIGQUERY` and secrets to switch."
        )
    st.sidebar.markdown(
        "Need help? See the README for setup instructions and BigQuery configuration tips."
    )


if __name__ == "__main__":
    main()
