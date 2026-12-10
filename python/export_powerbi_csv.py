"""
Export single table customer_sales from PostgreSQL CRM-DB to data/powerbi/customer_sales.csv
and run end-to-end validation across PostgreSQL and all three CSV layers.
"""

from __future__ import annotations

import csv
import os
import sys
from datetime import date
from decimal import Decimal
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR / "database"))

import db_config  # noqa: E402

load_dotenv(dotenv_path=BASE_DIR / ".env")

POWERBI_CSV = BASE_DIR / "data" / "powerbi" / "customer_sales.csv"
RAW_CSV = BASE_DIR / "data" / "raw" / "customer_sales_raw.csv"
CLEAN_CSV = BASE_DIR / "data" / "cleaned" / "customer_sales_cleaned.csv"


def fmt_cell(val: object) -> str:
    if val is None:
        return ""
    if isinstance(val, date):
        return val.isoformat()
    if isinstance(val, Decimal):
        return f"{val:.2f}"
    return str(val)


def main() -> None:
    POWERBI_CSV.parent.mkdir(parents=True, exist_ok=True)

    with db_config.get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM customer_sales ORDER BY transaction_id ASC;")
            cols = [d[0] for d in cur.description]
            rows = cur.fetchall()

            with POWERBI_CSV.open(mode="w", encoding="utf-8", newline="") as f:
                writer = csv.writer(f, quoting=csv.QUOTE_MINIMAL)
                writer.writerow(cols)
                for r in rows:
                    writer.writerow([fmt_cell(v) for v in r])

            cur.execute("SELECT SUM(revenue), SUM(cost), SUM(profit) FROM customer_sales;")
            db_rev, db_cost, db_profit = cur.fetchone()

    # Reconcile all 3 CSV files against PostgreSQL totals
    for label, path in [("raw", RAW_CSV), ("cleaned", CLEAN_CSV), ("powerbi", POWERBI_CSV)]:
        with path.open(mode="r", encoding="utf-8", newline="") as f:
            csv_rows = list(csv.DictReader(f))
        c_rev = sum(Decimal(r["revenue"]) for r in csv_rows)
        c_cost = sum(Decimal(r["cost"]) for r in csv_rows)
        c_profit = sum(Decimal(r["profit"]) for r in csv_rows)
        assert len(csv_rows) == len(rows), f"Row mismatch in {label}"
        assert (c_rev, c_cost, c_profit) == (db_rev, db_cost, db_profit), f"Financial mismatch in {label}"

    print(
        f"Exported {POWERBI_CSV.relative_to(BASE_DIR)} ({len(rows):,} rows, "
        f"{os.path.getsize(POWERBI_CSV) / 1024:,.1f} KB) | "
        f"Reconciled Revenue=₹{db_rev:,.2f}, Cost=₹{db_cost:,.2f}, Profit=₹{db_profit:,.2f}"
    )


if __name__ == "__main__":
    main()
