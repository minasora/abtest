"""Overview page: headline metrics and histogram visuals."""

from __future__ import annotations

import streamlit as st

from core.config import load_app_config
from core.repository import list_base_dates
from core.services import fetch_ab_run
from ui.charts import delta_p10_histogram
from ui.tables import render_kpi_metrics

LABEL_OPTIONS = ["click_f", "apply_f", "pc_f"]
SCORE_OPTIONS = [
    "pred_multi",
    "pred_send_to_click",
    "pred_click_to_apply",
    "pred_apply_to_pc",
]


st.title("Overview")
config = load_app_config()
base_dates = list_base_dates()
if len(base_dates) < 2:
    st.warning("At least two base dates are required to compare cohorts.")
    st.stop()

col_dates = st.columns(2)
with col_dates[0]:
    baseline_date = st.selectbox(
        "Baseline date (A)",
        options=base_dates,
        index=base_dates.index(st.session_state.get("baseline_date", base_dates[0])),
    )
with col_dates[1]:
    challenger_date = st.selectbox(
        "Challenger date (B)",
        options=base_dates,
        index=base_dates.index(st.session_state.get("challenger_date", base_dates[-1])),
    )

col_metrics = st.columns(2)
with col_metrics[0]:
    label_col = st.selectbox(
        "Outcome label",
        options=LABEL_OPTIONS,
        index=LABEL_OPTIONS.index(st.session_state.get("selected_label", config.default_label)),
    )
with col_metrics[1]:
    score_col = st.selectbox(
        "Score column",
        options=SCORE_OPTIONS,
        index=SCORE_OPTIONS.index(st.session_state.get("selected_score", config.default_score)),
    )

threshold = st.slider(
    "ΔP@10 threshold",
    min_value=-0.5,
    max_value=0.5,
    value=float(st.session_state.get("delta_threshold", 0.0)),
    step=0.01,
    help="Users with ΔP@10 above/below this value populate the improved/worsened tables.",
)

st.session_state.update(
    {
        "baseline_date": baseline_date,
        "challenger_date": challenger_date,
        "selected_label": label_col,
        "selected_score": score_col,
        "delta_threshold": threshold,
    }
)

if baseline_date == challenger_date:
    st.error("Select two different base dates to compute deltas.")
    st.stop()

try:
    run = fetch_ab_run(
        baseline_date=baseline_date,
        challenger_date=challenger_date,
        label_col=label_col,
        score_col=score_col,
    )
except ValueError as exc:
    st.error(str(exc))
    st.stop()

st.session_state["latest_diff_df"] = run.diff_df
st.session_state["latest_ab_run"] = run

render_kpi_metrics(run.aggregates)

st.markdown("### ΔP@10 histogram")
chart = delta_p10_histogram(run.diff_df)
st.altair_chart(chart, use_container_width=True)

st.markdown("### Cohort snapshot")
summary_cols = st.columns(3)
summary_cols[0].metric("Users (baseline)", f"{len(run.metrics_a):,}")
summary_cols[1].metric("Users (challenger)", f"{len(run.metrics_b):,}")
summary_cols[2].metric("Users (union)", f"{len(run.diff_df['jobseerk_id'].unique()):,}")

st.caption(
    "Navigate to the other pages for detailed cohorts, user drilldowns, and job-level views."
)
