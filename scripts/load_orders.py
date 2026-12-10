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

    with open(RAW, newline="") as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames
        existing_rows = list(reader)

    existing_keys = {
        tuple(row.get(fieldname) for fieldname in fieldnames)
        for row in existing_rows
    }
    new_rows = [
        row
        for row in rows
        if tuple(row.get(fieldname) for fieldname in fieldnames) not in existing_keys
    ]

    with open(RAW, "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writerows(new_rows)

    print(f"Loaded {len(new_rows)} rows for {args.date}")


if __name__ == "__main__":
    main()
