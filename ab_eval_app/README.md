# A/B Precision Evaluator

Modular Streamlit application for comparing A/B recommendation model precision across base dates. The app emphasises clean boundaries between configuration, data access, metrics, and UI for easy extension and testability.

## Features

- Dummy and BigQuery run modes driven by configuration.
- Per-user precision@K (K = 3, 5, 10) with cohort deltas and KPI cards.
- Altair Delta P@10 histogram, improved vs worsened tables (Top-50) with CSV export.
- User drill-down with inline React job cards rendered via `st.components.v1.html` using React UMD bundles.
- Job explorer highlighting rank and score shifts.
- Pure metric layer with pytest coverage.

## Project layout

```
ab_eval_app/
  app.py
  core/
  pages/
  ui/
  sql/
  tests/
  .streamlit/
```

Streamlit automatically discovers multi-page apps via the `pages/` directory.

## Quickstart (DUMMY mode)

```powershell
# optional: create and activate a virtual environment
python -m venv .venv
.venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```

Dummy mode ships with deterministic data for base dates `2025-10-20` (baseline) and `2025-10-27` (challenger). Adjust dates, scores, and labels from the Overview page to explore the rest of the dashboard.

## Switching to BIGQUERY

1. Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml`.
2. Populate the `[app]` section with your scoring table and the `[gcp]` section with project/location plus service account credentials.
3. Set `mode = "BIGQUERY"` in secrets or export `APP_MODE=BIGQUERY`.
4. Ensure the BigQuery API is enabled and the service account has `bigquery.dataViewer` (and `bigquery.jobUser` for query execution).

Sample query usage with the Google Cloud client:

```python
from google.cloud import bigquery

client = bigquery.Client(project="your-gcp-project")
query = """
    SELECT *
    FROM `your_dataset.your_scoring_log_table`
    WHERE base_date = @base_date
"""
job = client.query(
    query,
    job_config=bigquery.QueryJobConfig(
        query_parameters=[
            bigquery.ScalarQueryParameter("base_date", "STRING", "2025-10-27"),
        ]
    ),
)
df = job.result().to_dataframe()
```

Alternatively, leverage `pandas_gbq`:

```python
from pandas_gbq import read_gbq

df = read_gbq(
    "SELECT * FROM `your_dataset.your_scoring_log_table` WHERE base_date = '2025-10-27'",
    project_id="your-gcp-project",
)
```

With secrets in place, restart the Streamlit app; all pages automatically use BigQuery-backed data via `core.repository` and `core.services`.

## Tests and formatting

```powershell
make test
make format
make lint
```

`tests/test_metrics.py` covers precision calculations and aggregation logic, while `tests/test_selectors.py` validates selector helpers and ranking behaviour.

## Design notes

- **Core layer** (`core/`): configuration, data models, dummy generation, data access, metrics, and service orchestration.
- **UI layer** (`ui/`): chart/table helpers and inline React components used by Streamlit pages.
- **Pages** (`pages/`): thin presentation layer that pulls data via `core.services.fetch_ab_run` and renders UI components.
- **Caching**: IO-heavy functions (`repository`, `services`, `bigquery_client`) use `st.cache_data`. Metrics remain pure and mutation-free.
- **Extensibility**: reference SQL under `sql/` captures potential warehouse rewrites; configuration centralises BigQuery settings to support alternate data sources.
