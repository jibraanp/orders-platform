# AGENTS.md

## Project

This repository turns the synthetic orders export into dbt models and a daily Airflow pipeline. The stack is Python, pandas/Jupyter, dbt-duckdb, DuckDB, and Apache Airflow.

## Commands

- Setup: `python -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt`
- dbt validation: `dbt debug && dbt build --target dev`
- Focused dbt build: `dbt build --select stg_orders fct_daily_revenue --target dev`
- Airflow test: `airflow dags test orders_daily 2026-01-15`
- Load one incoming file: `python scripts/load_orders.py --date 2026-01-15`

## Conventions

- Put source cleaning in `models/staging/` and aggregations in `models/marts/`.
- Use snake_case model, column, and task names.
- Keep Airflow imports light: do not query DuckDB or perform file work at DAG import time.
- Use `{{ ds }}` for pipeline dates. Never use `datetime.now()` or nondeterministic date values in DAG tasks.
- Use `schedule=` and `catchup=False` in DAG definitions.
- Reuse `dags/helpers/warehouse.py` for warehouse reads.
- Keep dbt changes under the `dev` target unless they are being validated by the Airflow DAG under `prod`.

## Safety and correctness

- Never add customer or production data to this repository. The exercise data is synthetic.
- Always keep the notebook's cleaning rules: exclude addresses ending in `@test.com`, keep the latest row per `order_id` by `updated_at`, and convert pence to pounds.
- Preserve idempotent behavior: reloading the same incoming file must not duplicate existing raw rows.
- Quality failures must raise an exception; a warning or log message is not sufficient.
- Verify behavior from data, not from a successful command alone. The base export must produce 206 clean orders and £9619.75 total revenue in `fct_daily_revenue`.
