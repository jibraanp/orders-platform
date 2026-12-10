# write-airflow-dag

Use this skill when creating or revising an Apache Airflow DAG for this repository.

## Requirements

- Declare a stable `dag_id` and use `schedule=`, not `schedule_interval`.
- Set `catchup=False`, explicit retries, and a bounded retry delay.
- Use the logical date template `{{ ds }}`. Never call `datetime.now()` or read the wall clock to choose input dates.
- Keep module-level DAG parsing light. Put imports and warehouse queries inside task callables or task execution code.
- Pass data between tasks with the task's templated arguments or deterministic file paths, not mutable module globals.
- Load raw files through `scripts/load_orders.py --date {{ ds }}`.
- Run only the dbt models needed for the pipeline:
  `dbt build --target prod --select stg_orders fct_daily_revenue`
- Use `dags/helpers/warehouse.py` for post-build warehouse checks.
- Quality checks must raise `RuntimeError` or another exception for missing, empty, or incorrect results. Logging alone is insufficient.
- Make the raw loader idempotent. Re-executing the same logical date must not append duplicate rows.
- For local testing, use `airflow dags test <dag_id> <logical_date>`.

## Review checklist

1. The DAG parses without database or file queries.
2. The logical date is used for every date-sensitive operation.
3. Backfills and reruns cannot duplicate raw data.
4. dbt writes to `prod`, while agent and developer commands use `dev`.
5. The quality check is after dbt and fails the task on invalid output.
