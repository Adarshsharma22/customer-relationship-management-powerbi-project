# Customer Relationship Management (CRM) — Single-Table Indian Sales Project

A streamlined **Single-Table PostgreSQL & Python CRM Analytics** project built on synthetic Indian sales data covering **all 28 Indian States and 8 Union Territories** (`20` unique customers per state/UT = `720` unique customers, `1,800` transactions).

---

## Project Structure

```text
Customer-Relationship-Management/
├── .env                                    # Local PostgreSQL configuration (gitignored)
├── .env.example                            # Environment variable template
├── .gitignore                              # Protects .env and caches
├── requirements.txt                        # python-dotenv & psycopg[binary]
├── database/
│   └── db_config.py                        # .env-based PostgreSQL connection helper
├── python/
│   ├── generate_customer_sales.py          # Generates synthetic Indian raw dataset
│   ├── clean_customer_sales.py             # Validates & cleans raw -> cleaned CSV
│   ├── load_customer_sales.py              # Creates & loads public.customer_sales in CRM-DB
│   └── export_powerbi_csv.py               # Exports & reconciles data/powerbi/customer_sales.csv
├── sql/
│   └── 01_create_customer_sales_table.sql  # Single-table DDL, CHECK constraints & indexes
├── data/
│   ├── raw/customer_sales_raw.csv          # Raw generated dataset (1,800 rows)
│   ├── cleaned/customer_sales_cleaned.csv  # Validated dataset (1,800 rows)
│   └── powerbi/customer_sales.csv          # Power BI-ready export (1,800 rows)
├── documentation/
│   ├── OLD_DATABASE_CLEANUP_REPORT.md      # Step 1 backup & cleanup verification
│   ├── data_dictionary.md                  # Single-table column, region & INR specs
│   └── dataset_summary_report.md           # Verified metrics & validation checks
└── backups/old_crm_backup/                 # Full backup of previous 6-table CRM project
```

---

## Database Configuration

- **Database:** `CRM-DB` (PostgreSQL `18.6`)
- **Single Active Table:** `public.customer_sales` (`1,800` transactions, `720` unique customers, `36` states/UTs)
- **Credentials:** Loaded automatically from `.env` using `python-dotenv` via [database/db_config.py](database/db_config.py).

---

## How to Run the Pipeline

```powershell
# 1. Install dependencies (if needed)
python -m pip install -r requirements.txt

# 2. Generate raw CSV -> clean/validate -> load into CRM-DB -> export Power BI CSV
python python/generate_customer_sales.py
python python/clean_customer_sales.py
python python/load_customer_sales.py
python python/export_powerbi_csv.py
```

---

## Documentation
- [Data Dictionary](documentation/data_dictionary.md)
- [Dataset Summary & Validation Report](documentation/dataset_summary_report.md)
- [Old Database Cleanup Report](documentation/OLD_DATABASE_CLEANUP_REPORT.md)
