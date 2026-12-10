"""Daily orders load and dbt quality pipeline."""

from datetime import timedelta

import pendulum
from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.operators.python import PythonOperator


def check_daily_revenue(logical_date: str) -> None:
    """Raise loudly if the prod daily revenue table is missing or empty."""
    from helpers.warehouse import count_rows

    row_count = count_rows("fct_daily_revenue", order_date=logical_date)
    if row_count != 1:
        raise RuntimeError(
            f"Quality check failed for {logical_date}: "
            f"expected 1 fct_daily_revenue row, found {row_count}"
        )


with DAG(
    dag_id="orders_daily",
    description="Load the incoming orders file and rebuild focused dbt models",
    start_date=pendulum.datetime(2026, 1, 15, tz="UTC"),
    schedule="0 1 * * *",
    catchup=False,
    retries=2,
    retry_delay=timedelta(minutes=5),
    max_active_runs=1,
    tags=["orders", "dbt"],
) as dag:
    load_orders = BashOperator(
        task_id="load_orders",
        bash_command="python scripts/load_orders.py --date {{ ds }}",
    )

    dbt_build = BashOperator(
        task_id="dbt_build",
        bash_command=(
            "dbt build --target prod "
            "--select stg_orders fct_daily_revenue"
        ),
    )

    check_quality = PythonOperator(
        task_id="check_quality",
        python_callable=check_daily_revenue,
        op_kwargs={"logical_date": "{{ ds }}"},
    )

    load_orders >> dbt_build >> check_quality
