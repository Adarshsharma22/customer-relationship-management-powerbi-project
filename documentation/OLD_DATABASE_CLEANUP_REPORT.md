# Old CRM Database Cleanup & Backup Report (Step 1)

**Date:** 2026-12-09  
**Target Database:** `CRM-DB` (`PostgreSQL 18.6` on `localhost:5432`)  
**Goal:** Back up the previous 6-table CRM project completely, remove all old schema objects/datasets/outdated scripts, and prepare the clean folder structure for the upcoming single flat table architecture.

---

## 1. Backup Summary (`backups/old_crm_backup/`)

All PostgreSQL objects and project files were backed up and verified **before** any deletion occurred (`88` files total inside `backups/old_crm_backup/`).

### 1.1 PostgreSQL Backups (`backups/old_crm_backup/postgresql/`)
Created using `pg_dump (PostgreSQL) 18.6` and verified with `pg_restore --list` (`74` TOC entries):

| Backup File | Scope | Size (bytes) | Verification |
| :--- | :--- | :---: | :--- |
| `CRM-DB_full.dump` | Full `CRM-DB` custom-format archive | 734,124 | `pg_restore --list` -> 74 TOC entries |
| `CRM-DB_full.sql` | Full `CRM-DB` plain SQL script | 2,730,652 | Non-empty, verified |
| `customers.sql` | `public.customers` table dump | 580,232 | Non-empty, verified |
| `products.sql` | `public.products` table dump | 74,570 | Non-empty, verified |
| `orders.sql` | `public.orders` table dump | 506,465 | Non-empty, verified |
| `order_items.sql` | `public.order_items` table dump | 545,276 | Non-empty, verified |
| `payments.sql` | `public.payments` table dump | 504,415 | Non-empty, verified |
| `customer_interactions.sql` | `public.customer_interactions` table dump | 508,163 | Non-empty, verified |

### 1.2 Project File Backups
- `backups/old_crm_backup/data/` — 19 files (`raw/`, `cleaned/`, `powerbi/` CSVs and `.gitkeep`)
- `backups/old_crm_backup/database/` — 11 files (previous 6-table Python scripts, `README.md`, `db_config.py`)
- `backups/old_crm_backup/documentation/` — 14 files (all previous ER diagrams, audit reports, guides, and insights)
- `backups/old_crm_backup/powerbi/` — 5 files (previous DAX, Power Query M, and theme JSON files)
- `backups/old_crm_backup/sql/` — 30 files (previous schema, cleaning, query, and view SQL scripts)
- `backups/old_crm_backup/README.md` — Previous root README

---

## 2. Old Database & File Cleanup Executed

### 2.1 PostgreSQL `CRM-DB` Cleanup
- Dropped **14 old analytical views** (`vw_customer_360`, `vw_customer_interactions_summary`, `vw_dim_customers`, `vw_dim_date`, `vw_dim_products`, `vw_fact_customer_interactions`, `vw_fact_order_items`, `vw_fact_orders`, `vw_fact_payments`, `vw_monthly_revenue_summary`, `vw_payment_reconciliation`, `vw_product_category_performance`, `vw_sales_fact`, `vw_state_performance`).
- Dropped **6 old relational tables** (`customer_interactions`, `payments`, `order_items`, `orders`, `products`, `customers`) via `DROP TABLE ... CASCADE`, removing all associated primary keys, foreign keys, `CHECK` constraints, sequences, and 25 indexes.
- Ran `DROP SCHEMA IF EXISTS raw_staging CASCADE;`.
- Preserved the `CRM-DB` database itself and left unrelated PostgreSQL databases (`customer_retention_db`, `monarque_reality`, `postgres`) untouched.

### 2.2 Active Project Files Cleaned
- Cleared all old active CSVs from `data/raw/`, `data/cleaned/`, and `data/powerbi/`.
- Removed outdated SQL scripts and subfolders under `sql/`.
- Removed outdated 6-table/14-view Power BI assets (`powerbi/`).
- Removed outdated 6-table Python scripts from `database/` while preserving `database/db_config.py`.
- Removed outdated schema, relationship, DAX, and audit markdown files from `documentation/`.
- Reset root `README.md` to reflect the clean single-table transition state.

---

## 3. Post-Cleanup Verification

| Verification Check | Observed Result | Status |
| :--- | :--- | :---: |
| Backup exists (`backups/old_crm_backup/`) | `88` files verified (`CRM-DB_full.dump` + SQL + folders) | **PASS** |
| PostgreSQL connection to `CRM-DB` | Connected as `'postgres'` (`PostgreSQL 18.6`) | **PASS** |
| Active tables in `CRM-DB` (`public`) | `0` tables | **PASS** |
| Active views in `CRM-DB` (`public`) | `0` views | **PASS** |
| Active indexes & constraints (`public`) | `0` indexes, `0` constraints, `0` `raw_staging` | **PASS** |
| Unrelated PostgreSQL databases intact | `['CRM-DB', 'customer_retention_db', 'monarque_reality', 'postgres']` | **PASS** |
| Active datasets removed | `0` files in `data/raw/`, `data/cleaned/`, `data/powerbi/` | **PASS** |
| Configuration & dependencies preserved | `.env`, `.env.example`, `.gitignore`, `requirements.txt`, `database/db_config.py` intact | **PASS** |
| New folder structure prepared | `database/`, `data/raw/`, `data/cleaned/`, `data/powerbi/`, `sql/`, `python/`, `documentation/` exist | **PASS** |
| New dataset generated yet | Not generated (per Step 1 scope) | **PASS** |
