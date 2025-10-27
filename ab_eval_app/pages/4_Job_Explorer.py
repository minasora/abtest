"""Job-centric explorer for rank and score shifts."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from core.config import load_app_config
from core.services import fetch_ab_run


st.title("Job explorer")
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

if run.baseline_df.empty or run.challenger_df.empty:
    st.info("Missing data for one of the selected dates.")
    st.stop()

base = run.baseline_df.copy()
chal = run.challenger_df.copy()
base["rank_A"] = base.groupby("jobseerk_id")[score_col].rank(
    method="first", ascending=False
)
chal["rank_B"] = chal.groupby("jobseerk_id")[score_col].rank(
    method="first", ascending=False
)

cols_to_keep = [
    "jobseerk_id",
    "job_id",
    "title",
    "company",
    score_col,
]
merged = pd.merge(
    base[cols_to_keep + ["rank_A"]],
    chal[cols_to_keep + ["rank_B"]],
    on=["jobseerk_id", "job_id"],
    how="inner",
    suffixes=("_A", "_B"),
)

if merged.empty:
    st.info("No overlapping jobs between the two dates for shared users.")
    st.stop()

merged["rank_shift"] = merged["rank_A"] - merged["rank_B"]
merged["score_shift"] = merged[f"{score_col}_B"] - merged[f"{score_col}_A"]
merged["abs_rank_shift"] = merged["rank_shift"].abs()

company_options = ["All"] + sorted(c for c in merged["company_A"].dropna().unique())
company_filter = st.selectbox("Filter by company", options=company_options)
if company_filter != "All":
    merged = merged[merged["company_A"] == company_filter]

if merged.empty:
    st.info("No results after applying filters.")
    st.stop()

sort_option = st.radio(
    "Sort by",
    options=["Largest upward movement", "Largest downward movement", "Score gain"],
    index=0,
)
if sort_option == "Largest upward movement":
    merged = merged.sort_values("rank_shift", ascending=True)
elif sort_option == "Largest downward movement":
    merged = merged.sort_values("rank_shift", ascending=False)
else:
    merged = merged.sort_values("score_shift", ascending=False)

limit = st.slider("Rows to display", min_value=10, max_value=200, value=50, step=10)
columns = [
    "jobseerk_id",
    "job_id",
    "title_A",
    "company_A",
    "rank_A",
    "rank_B",
    "rank_shift",
    f"{score_col}_A",
    f"{score_col}_B",
    "score_shift",
]

st.dataframe(
    merged[columns].head(limit).style.format(precision=3),
    use_container_width=True,
    hide_index=True,
)

with st.expander("Download CSV", expanded=False):
    csv = merged[columns].to_csv(index=False)
    st.download_button(
        "Download filtered results",
        data=csv,
        file_name="job_rank_shifts.csv",
        mime="text/csv",
    )

st.caption(
    "Rank shift = baseline rank minus challenger rank (positive means the job moved down in the list)."
)
