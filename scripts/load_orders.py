"""Load one day's incoming orders file into the raw export.

Usage: python scripts/load_orders.py --date 2026-01-15

Reads data/incoming/raw_orders_<date>.csv and adds its rows to data/raw_orders.csv,
which is what the dbt source reads.
"""
import argparse
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw_orders.csv"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--date", required=True, help="Day to load, YYYY-MM-DD")
    args = parser.parse_args()

    incoming = ROOT / "data" / "incoming" / f"raw_orders_{args.date}.csv"
    if not incoming.exists():
        raise SystemExit(f"No incoming file for {args.date}: {incoming}")

    with open(incoming, newline="") as f:
        rows = list(csv.DictReader(f))

    with open(RAW, "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writerows(rows)

    print(f"Loaded {len(rows)} rows for {args.date}")


if __name__ == "__main__":
    main()
