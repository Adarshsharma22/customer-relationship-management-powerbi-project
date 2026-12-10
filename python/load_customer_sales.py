"""
Create single table customer_sales in PostgreSQL CRM-DB and load cleaned CSV data.

Reads credentials from .env via database/db_config.py (python-dotenv).
Enforces that customer_sales is the ONLY table in CRM-DB.
"""

from __future__ import annotations

import sys
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR / "database"))

import db_config  # noqa: E402

load_dotenv(dotenv_path=BASE_DIR / ".env")

DDL_PATH = BASE_DIR / "sql" / "01_create_customer_sales_table.sql"
CLEAN_CSV = BASE_DIR / "data" / "cleaned" / "customer_sales_cleaned.csv"


def main() -> None:
    ddl_sql = DDL_PATH.read_text(encoding="utf-8")

    with db_config.get_connection() as conn:
        with conn.cursor() as cur:
            # 1. Create single table customer_sales + indexes + constraints
            cur.execute(ddl_sql)

            # 2. Load cleaned CSV via COPY FROM STDIN
            copy_sql = (
                "COPY customer_sales FROM STDIN "
                "WITH (FORMAT csv, HEADER true, ENCODING 'UTF8')"
            )
            with cur.copy(copy_sql) as copy, CLEAN_CSV.open("rb") as f:
                while chunk := f.read(65536):
                    copy.write(chunk)

            # 3. Verify ONLY ONE table exists in public schema
            cur.execute(
                "SELECT tablename FROM pg_tables WHERE schemaname = 'public' ORDER BY tablename;"
            )
            tables = [r[0] for r in cur.fetchall()]
            if tables != ["customer_sales"]:
                raise RuntimeError(f"Expected only ['customer_sales'], found {tables}")

            cur.execute("SELECT COUNT(*), COUNT(DISTINCT customer_id), COUNT(DISTINCT state) FROM customer_sales;")
            tx_cnt, cust_cnt, st_cnt = cur.fetchone()

        conn.commit()

    print(
        f"Loaded PostgreSQL CRM-DB.public.customer_sales -> "
        f"{tx_cnt:,} transactions, {cust_cnt} unique customers, {st_cnt} states/UTs. "
        f"Active tables: {tables}"
    )


if __name__ == "__main__":
    main()
