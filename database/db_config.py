"""
PostgreSQL configuration and connection helper for the CRM project.

Loads environment variables from the project root .env file using python-dotenv.
Never hardcode database credentials in Python files.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
ENV_PATH = PROJECT_ROOT / ".env"

# Load variables from .env if present (existing process env vars take precedence)
load_dotenv(dotenv_path=ENV_PATH)

PLACEHOLDER_PASSWORDS = {"", "your_postgres_password_here", "your_password_here"}


def get_db_config(database_override: str | None = None) -> dict[str, Any]:
    """Read PostgreSQL connection settings from environment variables."""
    host = os.getenv("DB_HOST")
    port_raw = os.getenv("DB_PORT")
    dbname = database_override or os.getenv("DB_NAME")
    user = os.getenv("DB_USER")
    password = os.getenv("DB_PASSWORD")
    sslmode = os.getenv("DB_SSLMODE", "prefer")

    missing = [
        name
        for name, val in (
            ("DB_HOST", host),
            ("DB_PORT", port_raw),
            ("DB_NAME", dbname),
            ("DB_USER", user),
            ("DB_PASSWORD", password),
        )
        if not val
    ]
    if missing:
        raise RuntimeError(
            f"Missing required database environment variable(s): {', '.join(missing)}. "
            f"Configure them in {ENV_PATH}."
        )

    if str(password) in PLACEHOLDER_PASSWORDS:
        raise RuntimeError(
            f"DB_PASSWORD in {ENV_PATH} is still set to a placeholder value. "
            "Set your actual PostgreSQL password in .env before connecting."
        )

    return {
        "host": host,
        "port": int(str(port_raw)),
        "dbname": dbname,
        "user": user,
        "password": password,
        "sslmode": sslmode,
    }


def get_connection(database_override: str | None = None):
    """Create and return a psycopg PostgreSQL connection using .env configuration."""
    import psycopg

    cfg = get_db_config(database_override=database_override)
    return psycopg.connect(
        host=cfg["host"],
        port=cfg["port"],
        dbname=cfg["dbname"],
        user=cfg["user"],
        password=cfg["password"],
        sslmode=cfg["sslmode"],
    )


def verify_connection() -> None:
    """Test connectivity to the configured PostgreSQL database."""
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT current_database(), current_user, version();")
            dbname, user, version = cur.fetchone()
            print(f"Connected to database='{dbname}' as user='{user}' ({version.split(',')[0]})")


if __name__ == "__main__":
    verify_connection()
