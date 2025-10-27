"""User drilldown with React-rendered job cards."""

from __future__ import annotations

import streamlit as st

from core.config import load_app_config
from core.selectors import topk_for_user
from core.services import fetch_ab_run
from ui.components.react_jobcards import render_jobcards


st.title("User drilldown")
config = load_app_config()
baseline_date = st.session_state.get("baseline_date", config.default_base_dates[0])
challenger_date = st.session_state.get("challenger_date", config.default_base_dates[1])
label_col = st.session_state.get("selected_label", config.default_label)
score_col = st.session_state.get("selected_score", config.default_score)

if baseline_date == challenger_date:
    st.error("Select different dates on the Overview page to analyse deltas.")
    st.stop()

run = fetch_ab_run(
    baseline_date=baseline_date,
    challenger_date=challenger_date,
    label_col=label_col,
    score_col=score_col,
)

if run.diff_df.empty:
    st.info("No overlapping users found between the selected dates.")
    st.stop()

order = st.radio("Sort users by", options=["Largest ΔP@10", "Smallest ΔP@10"], index=0)
ascending = order == "Smallest ΔP@10"
users_sorted = run.diff_df.sort_values("dp10", ascending=ascending)
user_id = st.selectbox("Select user", options=users_sorted["jobseerk_id"].tolist())

user_row = run.diff_df[run.diff_df["jobseerk_id"] == user_id].iloc[0]
metrics_cols = st.columns(3)
metrics_cols[0].metric("P@3 Δ", f"{user_row['dp3']:+.3f}")
metrics_cols[1].metric("P@5 Δ", f"{user_row['dp5']:+.3f}")
metrics_cols[2].metric("P@10 Δ", f"{user_row['dp10']:+.3f}")

baseline_items = topk_for_user(run.baseline_df, user_id, score_col=score_col, label_col=label_col, k=10)
challenger_items = topk_for_user(run.challenger_df, user_id, score_col=score_col, label_col=label_col, k=10)

if not baseline_items and not challenger_items:
    st.info("No records available for the selected user.")
else:
    render_jobcards(
        user_id=user_id,
        baseline_date=baseline_date,
        challenger_date=challenger_date,
        baseline=baseline_items,
        challenger=challenger_items,
        height=520,
    )

    with st.expander("Top-10 records (raw)", expanded=False):
        st.write("Baseline")
        st.dataframe(
            run.baseline_df[run.baseline_df["jobseerk_id"] == user_id]
            .sort_values(score_col, ascending=False)
            .head(10)
            .reset_index(drop=True),
            use_container_width=True,
        )
        st.write("Challenger")
        st.dataframe(
            run.challenger_df[run.challenger_df["jobseerk_id"] == user_id]
            .sort_values(score_col, ascending=False)
            .head(10)
            .reset_index(drop=True),
            use_container_width=True,
        )
