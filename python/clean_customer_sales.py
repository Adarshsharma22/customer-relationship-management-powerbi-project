"""
Validate and clean data/raw/customer_sales_raw.csv -> data/cleaned/customer_sales_cleaned.csv.

Checks enforced:
  - Exactly 720 unique customers.
  - Exactly 20 unique customers per state/UT across all 36 Indian states & UTs.
  - Zero duplicate transaction_ids.
  - Zero missing mandatory fields.
  - Positive revenue and positive cost; exact profit = revenue - cost.
  - Exact year, quarter, and full month name derived from ISO date.
  - Exact state -> region mapping (North, South, East, West, Central).
  - Valid type_of_sale ('Domestic' or 'Export').
"""

from __future__ import annotations

import csv
import os
import re
from collections import defaultdict
from datetime import datetime
from decimal import Decimal
from pathlib import Path

from dotenv import load_dotenv

from generate_customer_sales import STATE_TO_REGION

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(dotenv_path=BASE_DIR / ".env")

RAW_INPUT = BASE_DIR / "data" / "raw" / "customer_sales_raw.csv"
CLEAN_OUTPUT = BASE_DIR / "data" / "cleaned" / "customer_sales_cleaned.csv"

EXPECTED_COLUMNS = [
    "transaction_id",
    "customer_id",
    "customer_name",
    "state",
    "region",
    "date",
    "product",
    "revenue",
    "cost",
    "profit",
    "year",
    "quarter",
    "month",
    "type_of_sale",
]


def norm_space(val: str) -> str:
    return re.sub(r"\s+", " ", (val or "")).strip()


def clean_and_validate() -> None:
    with RAW_INPUT.open(mode="r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != EXPECTED_COLUMNS:
            raise ValueError(f"Unexpected columns: {reader.fieldnames}")
        raw_rows = list(reader)

    seen_tx_ids: set[int] = set()
    customers_per_state: dict[str, set[int]] = defaultdict(set)
    customer_states: dict[int, str] = {}
    cleaned_rows: list[dict[str, object]] = []

    for idx, r in enumerate(raw_rows, start=1):
        for col in EXPECTED_COLUMNS:
            if not norm_space(r[col]):
                raise ValueError(f"Missing mandatory field '{col}' at row {idx}")

        tx_id = int(norm_space(r["transaction_id"]))
        if tx_id in seen_tx_ids:
            raise ValueError(f"Duplicate transaction_id detected: {tx_id}")
        seen_tx_ids.add(tx_id)

        cust_id = int(norm_space(r["customer_id"]))
        cust_name = norm_space(r["customer_name"])
        state = norm_space(r["state"])
        if state not in STATE_TO_REGION:
            raise ValueError(f"Invalid Indian state/UT: '{state}' at tx {tx_id}")

        expected_region = STATE_TO_REGION[state]
        region = norm_space(r["region"])
        if region != expected_region:
            raise ValueError(f"Region mismatch for '{state}': got '{region}', expected '{expected_region}'")

        if cust_id in customer_states and customer_states[cust_id] != state:
            raise ValueError(f"Customer {cust_id} mapped to multiple states!")
        customer_states[cust_id] = state
        customers_per_state[state].add(cust_id)

        tx_date = datetime.strptime(norm_space(r["date"]), "%Y-%m-%d").date()
        expected_year = tx_date.year
        expected_quarter = f"Q{((tx_date.month - 1) // 3) + 1}"
        expected_month = tx_date.strftime("%B")

        year_val = int(norm_space(r["year"]))
        quarter_val = norm_space(r["quarter"])
        month_val = norm_space(r["month"])
        if (year_val, quarter_val, month_val) != (expected_year, expected_quarter, expected_month):
            raise ValueError(f"Date derivation mismatch at tx {tx_id}")

        revenue = Decimal(norm_space(r["revenue"])).quantize(Decimal("0.01"))
        cost = Decimal(norm_space(r["cost"])).quantize(Decimal("0.01"))
        profit = Decimal(norm_space(r["profit"])).quantize(Decimal("0.01"))
        if revenue <= 0 or cost <= 0:
            raise ValueError(f"Non-positive revenue/cost at tx {tx_id}: rev={revenue}, cost={cost}")
        if profit != (revenue - cost):
            raise ValueError(f"Profit mismatch at tx {tx_id}: {profit} != {revenue - cost}")

        type_of_sale = norm_space(r["type_of_sale"])
        if type_of_sale not in ("Domestic", "Export"):
            raise ValueError(f"Invalid type_of_sale '{type_of_sale}' at tx {tx_id}")

        cleaned_rows.append({
            "transaction_id": tx_id,
            "customer_id": cust_id,
            "customer_name": cust_name,
            "state": state,
            "region": region,
            "date": tx_date.isoformat(),
            "product": norm_space(r["product"]),
            "revenue": f"{revenue:.2f}",
            "cost": f"{cost:.2f}",
            "profit": f"{profit:.2f}",
            "year": year_val,
            "quarter": quarter_val,
            "month": month_val,
            "type_of_sale": type_of_sale,
        })

    # Global customer coverage validation
    if len(customers_per_state) != 36:
        raise ValueError(f"Expected 36 states/UTs, found {len(customers_per_state)}")
    for st, cids in customers_per_state.items():
        if len(cids) != 20:
            raise ValueError(f"State '{st}' has {len(cids)} unique customers (expected 20)")
    if len(customer_states) != 720:
        raise ValueError(f"Expected 720 unique customers, found {len(customer_states)}")

    cleaned_rows.sort(key=lambda x: int(x["transaction_id"]))
    CLEAN_OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with CLEAN_OUTPUT.open(mode="w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=EXPECTED_COLUMNS)
        writer.writeheader()
        writer.writerows(cleaned_rows)

    print(
        f"Validated & wrote {CLEAN_OUTPUT.relative_to(BASE_DIR)} -> "
        f"{len(cleaned_rows):,} rows, 720 unique customers across 36 states/UTs "
        f"({os.path.getsize(CLEAN_OUTPUT) / 1024:,.1f} KB)"
    )


if __name__ == "__main__":
    clean_and_validate()
