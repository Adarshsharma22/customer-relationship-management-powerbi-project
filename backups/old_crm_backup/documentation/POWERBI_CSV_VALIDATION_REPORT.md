# Final Power BI CSV Export & Reconciliation Validation Report

**Validation Date:** 2026-12-09  
**Source Database:** PostgreSQL 18.6 (`CRM-DB` at `localhost:5432`)  
**Export Target:** `data/powerbi/`  
**Generator Script:** [database/export_powerbi_csvs.py](../database/export_powerbi_csvs.py)

---

## 1. Exported Files Summary (`data/powerbi/`)

| File | PostgreSQL Rows | Exported CSV Rows | Unique PKs | File Size | SHA-256 Matches `data/cleaned/` | Status |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `customers.csv` | 5,050 | 5,050 | 5,050 | 566.5 KB | Yes | **PASS** |
| `products.csv` | 1,050 | 1,050 | 1,050 | 71.5 KB | Yes | **PASS** |
| `orders.csv` | 10,500 | 10,500 | 10,500 | 501.3 KB | Yes | **PASS** |
| `order_items.csv` | 21,999 | 21,999 | 21,999 | 550.9 KB | Yes | **PASS** |
| `payments.csv` | 10,774 | 10,774 | 10,774 | 499.7 KB | Yes | **PASS** |
| `customer_interactions.csv` | 5,500 | 5,500 | 5,500 | 497.8 KB | Yes | **PASS** |

---

## 2. Financial Totals Reconciliation (CSV vs PostgreSQL `CRM-DB`)

| Financial Metric | `data/powerbi/` CSV Total (INR) | PostgreSQL `CRM-DB` Total (INR) | Difference | Status |
| :--- | :---: | :---: | :---: | :---: |
| Products Catalog Sum (`products.price`) | ₹1,39,37,960.00 | ₹1,39,37,960.00 | ₹0.00 | **PASS** |
| Gross Order Value (`orders.total_amount`) | ₹44,62,27,293.00 | ₹44,62,27,293.00 | ₹0.00 | **PASS** |
| Gross Line Items (`order_items.quantity * unit_price`) | ₹44,62,27,293.00 | ₹44,62,27,293.00 | ₹0.00 | **PASS** |
| Net Realized Revenue (Excl. `Cancelled`/`Returned`) | ₹38,52,64,810.00 | ₹38,52,64,810.00 | ₹0.00 | **PASS** |
| Total Payments (`payments.amount`) | ₹45,72,27,519.00 | ₹45,72,27,519.00 | ₹0.00 | **PASS** |
| — Settled (`Success`) | ₹35,54,38,653.00 | ₹35,54,38,653.00 | ₹0.00 | **PASS** |
| — Refunded (`Refunded`) | ₹4,40,32,052.00 | ₹4,40,32,052.00 | ₹0.00 | **PASS** |
| — Pending (`Pending`) | ₹2,98,26,157.00 | ₹2,98,26,157.00 | ₹0.00 | **PASS** |
| — Failed (`Failed`) | ₹2,79,30,657.00 | ₹2,79,30,657.00 | ₹0.00 | **PASS** |

---

## 3. Structural & Integrity Checks

| Check | Status | Observed Result |
| :--- | :---: | :--- |
| Primary Keys preserved (`0` nulls, `0` duplicates) | **PASS** | All 6 tables have 100% unique non-null PKs. |
| Foreign Keys preserved (`0` orphan records) | **PASS** | `orders -> customers`, `order_items -> orders`, `order_items -> products`, `payments -> orders`, `customer_interactions -> customers` all have `0` orphans. |
| Date format standardisation (`^\d{4}-\d{2}-\d{2}$`) | **PASS** | 100% of `registration_date`, `order_date`, `payment_date`, and `interaction_date` values match ISO `YYYY-MM-DD`. |
| INR monetary precision (`^\d+\.\d{2}$`) | **PASS** | 100% of `price`, `total_amount`, `unit_price`, and `amount` values formatted to 2 decimal places. |
| Original `data/raw/` and `data/cleaned/` untouched | **PASS** | All 6 cleaned CSVs share identical SHA-256 digests with `data/powerbi/` exports; `data/raw/` remains unmodified. |
| Power BI dashboards / `.pbix` created | **PASS (None created)** | Per instructions, no dashboards or `.pbix` files were created. |

---

## 4. Final Status

**READY FOR POWER BI DESKTOP CSV IMPORT** — Import all 6 CSVs from `data/powerbi/` following [powerbi_csv_import_guide.md](powerbi_csv_import_guide.md) and apply [dax_measures_csv.dax](../powerbi/dax_measures_csv.dax).
