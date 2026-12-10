"""
Export Power BI-ready CSV files from PostgreSQL CRM-DB into data/powerbi/.

Reads database credentials exclusively from .env via python-dotenv (db_config.py).
Never modifies data/raw/ or data/cleaned/.
Preserves exact primary/foreign keys, ISO YYYY-MM-DD dates, and 2-decimal INR amounts.
"""

from __future__ import annotations

import csv
import os
from datetime import date
from decimal import Decimal
from pathlib import Path

from dotenv import load_dotenv

from db_config import PROJECT_ROOT, get_connection

load_dotenv(dotenv_path=PROJECT_ROOT / ".env")

POWERBI_DATA_DIR = PROJECT_ROOT / "data" / "powerbi"

TABLES: list[tuple[str, str, str]] = [
    ("customers", "customer_id", "customers.csv"),
    ("products", "product_id", "products.csv"),
    ("orders", "order_id", "orders.csv"),
    ("order_items", "order_item_id", "order_items.csv"),
    ("payments", "payment_id", "payments.csv"),
    ("customer_interactions", "interaction_id", "customer_interactions.csv"),
]


def format_cell(value: object) -> str:
    """Format PostgreSQL values consistently for Power BI CSV import."""
    if value is None:
        return ""
    if isinstance(value, date):
        return value.isoformat()
    if isinstance(value, Decimal):
        return f"{value:.2f}"
    return str(value)


def export_tables() -> None:
    POWERBI_DATA_DIR.mkdir(parents=True, exist_ok=True)

    with get_connection() as conn:
        with conn.cursor() as cur:
            for table_name, pk_col, filename in TABLES:
                cur.execute(f"SELECT * FROM {table_name} ORDER BY {pk_col} ASC;")
                columns = [desc[0] for desc in cur.description]
                rows = cur.fetchall()

                out_path = POWERBI_DATA_DIR / filename
                with out_path.open(mode="w", encoding="utf-8", newline="") as f:
                    writer = csv.writer(f, quoting=csv.QUOTE_MINIMAL)
                    writer.writerow(columns)
                    for row in rows:
                        writer.writerow([format_cell(val) for val in row])

                size_kb = os.path.getsize(out_path) / 1024
                print(f"Exported {out_path.name:<28} -> {len(rows):>6,} rows ({size_kb:,.1f} KB)")


if __name__ == "__main__":
    export_tables()
