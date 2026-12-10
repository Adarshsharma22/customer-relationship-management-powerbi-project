"""
Automated PostgreSQL setup and data loader for crm_database.

Reads all database credentials from .env via python-dotenv (database/db_config.py).
Creates crm_database if missing, applies schema & index scripts, loads cleaned
CSVs from data/cleaned/ via COPY FROM STDIN, and creates all Power BI views.
"""

from __future__ import annotations

from pathlib import Path

from dotenv import load_dotenv

from db_config import PROJECT_ROOT, get_connection, get_db_config

load_dotenv(dotenv_path=PROJECT_ROOT / ".env")

SQL_DIR = PROJECT_ROOT / "sql"
CLEAN_DATA_DIR = PROJECT_ROOT / "data" / "cleaned"

CLEANED_TABLES: list[tuple[str, str, str]] = [
    ("customers", "customer_id", "customers_cleaned.csv"),
    ("products", "product_id", "products_cleaned.csv"),
    ("orders", "order_id", "orders_cleaned.csv"),
    ("order_items", "order_item_id", "order_items_cleaned.csv"),
    ("payments", "payment_id", "payments_cleaned.csv"),
    ("customer_interactions", "interaction_id", "customer_interactions_cleaned.csv"),
]


def ensure_database_exists() -> None:
    """Create the target database if it does not already exist."""
    cfg = get_db_config()
    target_db = str(cfg["dbname"])

    # Connect to default 'postgres' maintenance DB to check/create target DB
    with get_connection(database_override="postgres") as conn:
        conn.autocommit = True
        with conn.cursor() as cur:
            cur.execute("SELECT 1 FROM pg_database WHERE datname = %s;", (target_db,))
            if cur.fetchone():
                print(f"Database '{target_db}' already exists.")
            else:
                cur.execute(f'CREATE DATABASE "{target_db}" ENCODING \'UTF8\';')
                print(f"Created database '{target_db}'.")


def execute_sql_file(conn, sql_path: Path) -> None:
    """Execute a SQL script file against an open psycopg connection."""
    sql_text = sql_path.read_text(encoding="utf-8")
    with conn.cursor() as cur:
        cur.execute(sql_text)
    print(f"Executed {sql_path.relative_to(PROJECT_ROOT)}")


def load_cleaned_csvs(conn) -> None:
    """Truncate production tables and stream cleaned CSVs via COPY FROM STDIN."""
    with conn.cursor() as cur:
        cur.execute(
            "TRUNCATE TABLE customer_interactions, payments, order_items, orders, products, customers RESTART IDENTITY;"
        )
        for table_name, pk_col, filename in CLEANED_TABLES:
            csv_path = CLEAN_DATA_DIR / filename
            copy_sql = (
                f"COPY {table_name} FROM STDIN WITH (FORMAT csv, HEADER true, NULL '', ENCODING 'UTF8')"
            )
            with cur.copy(copy_sql) as copy, csv_path.open("rb") as f:
                while chunk := f.read(65536):
                    copy.write(chunk)

            cur.execute(
                f"SELECT setval(pg_get_serial_sequence('{table_name}', '{pk_col}'), "
                f"COALESCE((SELECT MAX({pk_col}) FROM {table_name}), 1));"
            )
            cur.execute(f"SELECT COUNT(*) FROM {table_name};")
            row_count = cur.fetchone()[0]
            print(f"Loaded {table_name:<24} -> {row_count:>6,} rows")


def main() -> None:
    ensure_database_exists()
    with get_connection() as conn:
        execute_sql_file(conn, SQL_DIR / "schema" / "02_create_tables.sql")
        execute_sql_file(conn, SQL_DIR / "schema" / "03_create_indexes.sql")
        load_cleaned_csvs(conn)
        execute_sql_file(conn, SQL_DIR / "views" / "01_powerbi_analytical_views.sql")
        execute_sql_file(conn, SQL_DIR / "views" / "02_powerbi_star_schema_views.sql")
        conn.commit()
    print("Database setup, data load, and Power BI views completed successfully.")


if __name__ == "__main__":
    main()
