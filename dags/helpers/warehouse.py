"""Small helpers for talking to the local DuckDB 'warehouse' from Airflow tasks."""
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PROD_DB = REPO / "orders_prod.duckdb"


def count_rows(table: str, **filters) -> int:
    """Count rows in a table of the prod database, e.g. count_rows("fct_daily_revenue", order_date="2026-01-15")."""
    import duckdb  # imported here so DAG files that use this stay light at parse time

    where = " and ".join(f"{column} = ?" for column in filters) or "true"
    with duckdb.connect(str(PROD_DB), read_only=True) as con:
        return con.execute(f"select count(*) from {table} where {where}", list(filters.values())).fetchone()[0]
