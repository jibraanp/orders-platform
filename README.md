# Orders platform: from notebook to pipeline

Hands-on exercises for **Quicker workflows with GenAI**.

An analyst has handed you `notebooks/orders_cleaning.ipynb`. It cleans the raw orders export and works out daily revenue, and it works on their laptop. Your job is to turn it into a tested, scheduled pipeline, with a coding agent doing the typing and you doing the engineering.

Use whichever coding agent your organisation has approved.

## What's in the repo

```
orders-platform/
├── data/
│   ├── raw_orders.csv            # raw export, 10–14 Jan 2026
│   └── incoming/                 # daily files still to load (15–17 Jan)
├── notebooks/
│   └── orders_cleaning.ipynb     # the analyst's notebook: your spec
├── models/
│   ├── sources.yml               # dbt source: DuckDB reads data/raw_orders.csv
│   ├── staging/                  # empty: exercise 1
│   └── marts/                    # empty: exercise 1
├── dags/
│   └── helpers/warehouse.py      # count_rows() helper for exercise 2
├── scripts/
│   └── load_orders.py            # loads one day's incoming file
├── tests/
├── dbt_project.yml
└── profiles.yml                  # two local DuckDB targets: dev and prod
```

There's no `AGENTS.md` yet. Writing it is the first step of exercise 1.

## Setup

You need Python 3.10 or later. On Windows, use WSL for Airflow (it doesn't run natively on Windows).

```bash
python -m venv .venv
source .venv/bin/activate          # Windows (WSL): same command
pip install -r requirements.txt

dbt debug                          # should end with "All checks passed!"
jupyter lab notebooks/orders_cleaning.ipynb
```

Run the notebook top to bottom and note the totals at the end. You'll need them.

### Airflow (exercise 2)

Airflow pins a lot of dependencies, so give it its own environment:

```bash
python -m venv .venv-airflow
source .venv-airflow/bin/activate
pip install -r requirements-airflow.txt

export AIRFLOW_HOME="$PWD/.airflow"
export AIRFLOW__CORE__DAGS_FOLDER="$PWD/dags"
export AIRFLOW__CORE__LOAD_EXAMPLES=False
airflow db migrate
```

You don't need the web UI for the exercise. `airflow dags test <dag_id> <date>` runs a DAG once, locally. If you'd like the UI, run `airflow standalone` and open http://localhost:8080.

## Exercise 1: Jupyter → dbt (about 40 min)

1. **Write `AGENTS.md`** (10 min). Cover the stack, the exact build and test commands, naming conventions and at least one safety rule.
2. **Prompt the agent** (15 min). Use the prompt anatomy (role, context, goal, constraints, skills, done-when). Ask it to create `stg_orders` and `fct_daily_revenue` from the notebook's logic, with tests. Point it at the notebook; don't paste it in.
3. **Verify** (10 min). `dbt build` must pass, and total orders and revenue in `fct_daily_revenue` must match the notebook exactly for the same CSV.
4. **Reflect** (5 min). What did the agent get wrong the first time? Turn it into a rule in `AGENTS.md`.

## Exercise 2: dbt → Airflow (about 40 min)

1. **Prompt the agent** (15 min). Ask for a daily DAG, `orders_daily`, that loads that day's raw file with `scripts/load_orders.py`, runs `dbt build` against the **prod** target, checks the result with `count_rows()` from `dags/helpers/warehouse.py`, and fails loudly if something is wrong.
2. **Review it like a pull request** (10 min). Don't edit the code yourself; tell the agent what's wrong. Your DAG must be:
   - **Idempotent:** dates come from the logical date (`{{ ds }}`), never `datetime.now()`
   - **Safe to schedule:** `catchup=False`, sensible retries
   - **Light at import:** no queries or heavy work at the top level
   - **Focused:** dbt builds only what it needs
   - **Loud:** the quality check raises an error, not a log line
   - **Modern:** `schedule=`, not `schedule_interval`
3. **Test it** (5 min): `airflow dags test orders_daily 2026-01-15` runs green.
4. **Capture it as a skill** (10 min). Write a `write-airflow-dag` skill (a `SKILL.md`) so the agent gets it right first time next time.

**Stretch:** run the DAG for 15, 16 and 17 January, then run 15 January again. Compare the row counts in `data/raw_orders.csv` and in `fct_daily_revenue` before and after. Is every step safe to re-run?

## Resetting

Exercise 2 changes `data/raw_orders.csv`. To start again:

```bash
git checkout -- data/raw_orders.csv
rm -f *.duckdb
```

## Ground rules

- Agents work against the **dev** target only. Only Airflow runs prod.
- Don't paste real customer data into any AI tool. This data is synthetic.
- Running isn't the same as correct. Check the numbers.
