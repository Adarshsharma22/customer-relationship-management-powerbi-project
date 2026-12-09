# Pre-Power BI Complete Project Audit Report

**Audit Date:** 2026-12-09  
**Target Database:** `CRM-DB` (PostgreSQL 18.6 on `localhost:5432`)  
**Audited Scope:** PostgreSQL schema, Indian raw & cleaned datasets, Python codebase & `.env` setup, SQL analysis & cleaning scripts, business logic reconciliation, and Power BI Star Schema readiness.

---

## Final Verdict: **READY FOR POWER BI**

All core database structures, referential integrity checks, Indian geographic/format validations, Python pipelines, SQL analytical queries (`q01`–`q20`), and all 14 Power BI views passed verification after fixing three identified bugs. One configuration warning (`CRM-DB` vs `crm_database` naming) and one GUI boundary (`NOT TESTED` inside Power BI Desktop GUI) are noted below.

---

## 1. Database Connection Status

| Check | Status | Observed Result |
| :--- | :---: | :--- |
| PostgreSQL TCP connection via `.env` (`db_config.py`) | **PASS** | Connected to database `'CRM-DB'` as `'postgres'` on `::1:5432` (`PostgreSQL 18.6 on x86_64-windows`). |
| All 6 relational tables exist in `public` | **PASS** | `customers`, `products`, `orders`, `order_items`, `payments`, `customer_interactions`. |
| Primary Keys & Unique constraints | **PASS** | All 6 tables have `PRIMARY KEY` (`*_pkey`); `customers` enforces `UNIQUE (email)`. |
| Foreign Keys & referential actions | **PASS** | `fk_orders_customer`, `fk_order_items_order`, `fk_order_items_product`, `fk_payments_order`, `fk_interactions_customer` verified via `pg_constraint`. |
| Performance indexes | **PASS** | 25 indexes verified across `public` (PK/UK indexes + B-tree indexes on FKs, dates, segments, states/cities, statuses). |
| `CHECK` constraints | **PASS** | Regex checks for Indian email, `+91` phone, 6-digit PIN, positive prices/quantities, non-negative amounts, and valid enums verified. |
| Orphan records across all FK relationships | **PASS** | `0` orphan `orders`, `0` orphan `order_items`, `0` orphan `payments`, `0` orphan `customer_interactions`. |
| Duplicate Primary Keys | **PASS** | `0` duplicate PKs across all 6 tables. |
| `raw_staging` schema in `CRM-DB` | **WARNING** | `raw_staging` is not pre-created in `CRM-DB` by `setup_database.py` (which loads `data/cleaned/` directly). Tested separately in an isolated temporary DB (`PASS`). |

---

## 2. Table-Wise Record Counts (`CRM-DB` vs Cleaned & Raw CSVs)

| Table | Raw CSV Rows (`data/raw/`) | Cleaned CSV Rows (`data/cleaned/`) | PostgreSQL `CRM-DB` Rows | Status |
| :--- | :---: | :---: | :---: | :---: |
| `customers` | 5,250 | 5,050 | **5,050** | **PASS** |
| `products` | 1,050 | 1,050 | **1,050** | **PASS** |
| `orders` | 10,500 | 10,500 | **10,500** | **PASS** |
| `order_items` | 21,999 | 21,999 | **21,999** | **PASS** |
| `payments` | 10,774 | 10,774 | **10,774** | **PASS** |
| `customer_interactions` | 5,500 | 5,500 | **5,500** | **PASS** |

---

## 3. Indian Dataset Validation Results

| Check | Status | Observed Result |
| :--- | :---: | :--- |
| All 28 Indian States & 8 Union Territories | **PASS** | `36` distinct canonical states/UTs verified in `CRM-DB` (`customers`). |
| State-to-City consistency | **PASS** | `0` invalid `(state, city)` pairs against canonical `INDIA_LOCATIONS`. |
| Customer email validation & uniqueness | **PASS** | `0` invalid emails; `0` duplicate non-null emails; `212` unrecoverable/missing raw emails cleanly stored as `NULL`. |
| Indian `+91` mobile number validation | **PASS** | `0` invalid phones; `0` duplicate non-null phones; `198` unrecoverable/missing raw phones cleanly stored as `NULL`. |
| 6-digit Indian PIN code validation | **PASS** | `0` invalid PIN codes (`^[1-9][0-9]{5}$`), `0` NULLs. |
| Age & Gender validation | **PASS** | `0` out-of-range ages (`18–100`), `127` missing/invalid raw ages stored as `NULL`; `0` NULL genders. |
| Duplicate customer removal | **PASS** | `80` duplicate `customer_id` rows + `120` duplicate customer profiles merged (`5,250 -> 5,050`), remapping `244` orders and `149` interactions with `0` orphans. |
| Negative prices, quantities, or amounts | **PASS** | `0` non-positive `products.price`, `order_items.quantity`, `order_items.unit_price`, or negative `orders.total_amount`/`payments.amount`. |
| Chronological date validity | **PASS** | `0` orders before `registration_date`; `0` payments before `order_date`; `0` interactions before `registration_date`. |
| Raw dataset immutability | **PASS** | `data/raw/*.csv` remain untouched with original seeded quality issues intact (`5,250` raw customers, etc.). |

---

## 4. Python Code Testing Results

| Check | Status | Observed Result |
| :--- | :---: | :--- |
| Installed dependencies (`requirements.txt`) | **PASS** | `python-dotenv 1.2.4` and `psycopg[binary] 3.3.10` installed and verified. |
| `.env`, `.env.example`, `.gitignore` setup | **PASS** | `.env` excluded in `.gitignore` (`!.env.example` preserved); no hardcoded DB passwords in any Python file. |
| `.env` validation & placeholder guard (`db_config.py`) | **PASS** | Missing/placeholder `DB_PASSWORD` raises explicit `RuntimeError`; valid `.env` connects cleanly to `CRM-DB`. |
| Bytecode compilation (`py_compile`) | **PASS** | `db_config.py`, `setup_database.py`, `generate_raw_data.py`, `clean_raw_data.py` all compile cleanly. |
| Dataset generation & cleaning scripts | **PASS** | Both `generate_raw_data.py` and `clean_raw_data.py` executed end-to-end with `python-dotenv` and matched expected row counts. |
| Automated DB setup & CSV loader (`setup_database.py`) | **PASS** | Executed against `CRM-DB`: created tables, indexes, loaded all 6 cleaned CSVs via `COPY FROM STDIN`, reset sequences, created 14 views. |

---

## 5. SQL Query & Script Testing Results

| Script Group | Status | Observed Result |
| :--- | :---: | :--- |
| Schema & index scripts (`02_create_tables.sql`, `03_create_indexes.sql`) | **PASS** | Executed cleanly in both `CRM-DB` and isolated `crm_audit_test`. |
| Staging & raw audit (`04_create_staging_tables.sql`, `01_data_quality_audit.sql`) | **PASS** | Tested in isolated `crm_audit_test` with `data/raw/*.csv`; surfaced all seeded raw quality issues cleanly. |
| SQL ETL cleaner (`01_clean_staging_to_production.sql`) | **PASS** *(Fixed)* | Initially produced `5,063` customers instead of `5,050`; fixed multi-pass deduplication and re-tested in `crm_audit_test` -> **5,050** customers, `0` errors. |
| All 20 analytical queries (`q01`–`q20`) | **PASS** *(2 Fixed)* | All 20 executed against `CRM-DB` with `0` SQL errors. Fixed `q01` and `q13` to evaluate realized orders consistently; re-verified. |
| All 14 PostgreSQL views (`01_powerbi_analytical_views.sql`, `02_powerbi_star_schema_views.sql`) | **PASS** | All 14 views (`vw_dim_*`, `vw_fact_*`, `vw_customer_360`, `vw_sales_fact`, etc.) queried cleanly in `CRM-DB`. |
| `01_create_database.sql` & `psql` `\copy` scripts (`05_import_raw_csv.sql`, `02_import_cleaned_csv.sql`) | **WARNING** | `01_create_database.sql` specifies `crm_database` whereas `.env` targets `CRM-DB`; `\copy` scripts were not invoked directly via `psql.exe` due to non-interactive shell password prompt (equivalent `COPY FROM STDIN` tested via `setup_database.py`). |

---

## 6. Relationship Validation Results

| Relationship | Cardinality | Orphan Count | Status |
| :--- | :---: | :---: | :---: |
| `customers (1) -> orders (N)` | `1:N` | `0` | **PASS** |
| `orders (1) -> order_items (N)` | `1:N` | `0` | **PASS** |
| `products (1) -> order_items (N)` | `1:N` | `0` | **PASS** |
| `orders (1) -> payments (N)` | `1:N` | `0` | **PASS** |
| `customers (1) -> customer_interactions (N)` | `1:N` | `0` | **PASS** |
| `vw_dim_date` coverage for all order/reg/payment/interaction dates | `1:N` | `0` unmatched | **PASS** |

---

## 7. Business Logic & Calculation Validation

| Validation Rule | Status | Verified Result |
| :--- | :---: | :--- |
| Order totals match `SUM(order_items.quantity * unit_price)` | **PASS** | `0` mismatches across all `10,500` orders. |
| Orders missing line items or payment records | **PASS** | `0` orders without `order_items`; `0` orders without `payments`. |
| Payment amount & method consistency with orders | **PASS** | `0` amount mismatches; `0` payment method mismatches (`274` orders have an extra `Failed` retry + `Success` row). |
| Payment status alignment with order status | **PASS** | `0` `Completed`/`Shipped` orders lacking a `Success` payment; `0` `Cancelled`/`Returned` orders holding an unrefunded `Success` payment. |
| Revenue consistency across queries & views | **PASS** | Net realized revenue (`order_status NOT IN ('Cancelled', 'Returned')`) equals **₹385,264,810.00** identically across `q04`, `q08`, `q13`, `q19`, `vw_sales_fact`, `vw_monthly_revenue_summary`, `vw_state_performance`, `vw_customer_360`, and `vw_product_category_performance`. |
| Settled vs Pending revenue reconciliation | **PASS** | Net realized revenue (`₹385,264,810.00`) minus confirmed `Success` payments (`₹355,438,653.00`) = `₹29,826,157.00` (exact sum of the `721` `Pending` payments). |
| Average Order Value (AOV) | **PASS** | Gross AOV = `₹42,497.84` (`446,227,293 / 10,500`); Net realized AOV = `₹42,589.52` (`385,264,810 / 9,046`). |
| Repeat vs New customers & Retention definition | **PASS** | Consistently defined on **realized orders** across `q01`, `q13`, `q14`, `q16`, `q18`, `vw_customer_360`, and DAX: `5,050` total = `2,673` Repeat (`2+` realized orders) + `1,534` One-Time (`1` realized order) + `843` No Realized Orders. Active realized buyers = `4,207` (`83.31%`); Repeat retention rate = `63.54%` (`2,673 / 4,207`). |

---

## 8. Identified Bugs & 9. Fixes Implemented

1. **Bug 1 — Repeat/Active Buyer Definition Mismatch in `q01` and `q13` (FIXED)**
   - *Issue*: `q01_total_customers.sql` and `q13_repeat_vs_new_customers.sql` counted all orders including `Cancelled` and `Returned`, reporting `4,420` active buyers and `3,080` repeat customers (`407` customers whose repeat order was cancelled/returned were misclassified as Repeat Customers), conflicting with `q14`, `q16`, `q18`, `vw_customer_360`, and Power BI DAX (`4,207` active realized buyers, `2,673` repeat realized buyers).
   - *Fix*: Updated [q01_total_customers.sql](../sql/queries/q01_total_customers.sql), [q13_repeat_vs_new_customers.sql](../sql/queries/q13_repeat_vs_new_customers.sql), [business_insights_report.md](business_insights_report.md), and [business_insights_and_conclusions.md](business_insights_and_conclusions.md) to evaluate active/new/repeat buyers consistently on realized orders (while `q01` also retains `customers_with_any_order = 4420` for full visibility). Re-tested and confirmed exact reconciliation (`₹385,264,810.00` total, `9,046` realized orders).

2. **Bug 2 — Incomplete Profile Deduplication in `sql/cleaning/01_clean_staging_to_production.sql` (FIXED)**
   - *Issue*: Single-pass `PARTITION BY COALESCE(email, phone, ...)` merged `107` of `120` duplicate profiles (`5,063` customers instead of `5,050`) when one copy had a valid email and the duplicate copy had a nullified/missing email.
   - *Fix*: Rewrote deduplication in [01_clean_staging_to_production.sql](../sql/cleaning/01_clean_staging_to_production.sql) into chained passes (`dedup_pass_email` -> `dedup_pass_phone` -> `dedup_profiles` identity signature). Re-tested in `crm_audit_test` and verified it outputs **5,050** customers cleanly.

3. **Issue 3 — Database Name Alignment (`CRM-DB` vs `crm_database`) (WARNING)**
   - *Detail*: `.env` points to `DB_NAME=CRM-DB` (and `CRM-DB` is fully populated), whereas [01_create_database.sql](../sql/schema/01_create_database.sql) and [postgresql_star_schema.pq](../powerbi/postgresql_star_schema.pq) reference `crm_database`. Kept non-destructive so existing scripts work for both; when connecting Power BI Desktop, select database **`CRM-DB`** (matching `.env`).

---

## 10. Remaining Issues

- **Power BI Desktop GUI Connection & Npgsql Client Driver**: **NOT TESTED** — PostgreSQL TCP/5432 access, view types (`date`, `numeric`, `integer`, `boolean`), and zero-NULL analytical fields are verified (`PASS`), while interactive opening inside `PBIDesktop.exe` (and whether `Npgsql` / SSL settings prompt in Power BI Desktop) requires interactive GUI execution on the workstation.
- **Unrecoverable Raw Contact Fields**: `212` customers have `NULL` `email`, `198` have `NULL` `phone`, and `127` have `NULL` `age` (intentionally preserved as `NULL` rather than fabricating synthetic personal contact info). None of these fields are used as Star Schema join keys or required KPIs.

---

## 11. Final Power BI Readiness Status

| Readiness Criterion | Status | Notes |
| :--- | :---: | :--- |
| All 14 analytical & Star Schema views accessible | **PASS** | `vw_dim_date` (2,557), `vw_dim_customers` (5,050), `vw_dim_products` (1,050), `vw_fact_orders` (10,500), `vw_fact_order_items` (21,999), `vw_fact_payments` (10,774), `vw_fact_customer_interactions` (5,500) + 7 summary views. |
| Star Schema relationships & date coverage | **PASS** | 100% FK integrity; `0` unmatched dates in `vw_dim_date`. |
| Date & INR monetary data types | **PASS** | All date columns typed `date`; all INR amounts/prices typed `numeric`. |
| No unexpected NULLs in key analytical columns | **PASS** | `0` NULLs in `state`, `city`, `customer_segment`, `indian_region`, `category`, `order_date`, `total_amount`, `line_total_inr`, `payment_status`. |
| No duplicate records inflating dashboard metrics | **PASS** | `0` duplicate PKs in any dimension or fact view. |
| Power BI Desktop GUI live import test | **NOT TESTED** | Requires interactive `PBIDesktop.exe` sign-in to `localhost:5432` / `CRM-DB`. |

**Overall Verdict:** **READY FOR POWER BI** — Connect Power BI Desktop to `localhost:5432` -> Database **`CRM-DB`** and import the `vw_dim_*` and `vw_fact_*` views.
