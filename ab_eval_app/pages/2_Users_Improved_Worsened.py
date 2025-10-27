"""Improved vs worsened user cohorts."""

from __future__ import annotations

import streamlit as st

from core.config import load_app_config
from core.selectors import improved_and_worsened
from core.services import fetch_ab_run
from ui.tables import render_diff_table, render_full_diff_download


st.title("Improved vs worsened users")
config = load_app_config()

baseline_date = st.session_state.get("baseline_date", config.default_base_dates[0])
challenger_date = st.session_state.get("challenger_date", config.default_base_dates[1])
label_col = st.session_state.get("selected_label", config.default_label)
score_col = st.session_state.get("selected_score", config.default_score)
threshold = float(st.session_state.get("delta_threshold", 0.0))

with st.expander("Run configuration", expanded=False):
    st.write(
        {
            "baseline_date": baseline_date,
            "challenger_date": challenger_date,
            "label": label_col,
            "score": score_col,
            "delta_threshold": threshold,
        }
    )

if baseline_date == challenger_date:
    st.error("Select different dates on the Overview page to analyse deltas.")
    st.stop()

run = fetch_ab_run(
    baseline_date=baseline_date,
    challenger_date=challenger_date,
    label_col=label_col,
    score_col=score_col,
)

st.write(
    f"Users with ΔP@10 greater than {threshold:+.2f} are considered improved; those below {threshold:+.2f} are worsened."
)

render_full_diff_download(run.diff_df)

improved_df, worsened_df = improved_and_worsened(run.diff_df, threshold)

render_diff_table("Improved users", improved_df, limit=50, key_suffix="improved")
render_diff_table("Worsened users", worsened_df, limit=50, key_suffix="worsened")
