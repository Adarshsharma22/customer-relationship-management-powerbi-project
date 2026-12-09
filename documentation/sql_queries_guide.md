# SQL Queries & Execution Guide (Step 2)

This guide documents all cleaning scripts, analytical queries (`q01`–`q20`), Power BI views, and how to execute them in PostgreSQL.

---

## 1. Execution Order (PostgreSQL `psql`)

Run from the project root directory (`Customer-Relationship-Management`). On Windows, if `psql` is not on your `PATH`, set `$psql = "C:\Program Files\PostgreSQL\18\bin\psql.exe"`.

### Path A: Load Cleaned CSVs Directly (Fastest)
```powershell
$psql = "C:\Program Files\PostgreSQL\18\bin\psql.exe"
& $psql -U postgres -d crm_database -f sql/cleaning/02_import_cleaned_csv.sql
& $psql -U postgres -d crm_database -f sql/views/01_powerbi_analytical_views.sql
```

### Path B: Clean Inside PostgreSQL from `raw_staging`
```powershell
$psql = "C:\Program Files\PostgreSQL\18\bin\psql.exe"
# Assumes Step 1 scripts (01..05) have already loaded raw_staging
& $psql -U postgres -d crm_database -f sql/cleaning/01_clean_staging_to_production.sql
& $psql -U postgres -d crm_database -f sql/views/01_powerbi_analytical_views.sql
```

### Run Any Business Analysis Query
```powershell
& $psql -U postgres -d crm_database -f sql/queries/q05_monthly_revenue_analysis.sql
```

Or run all 20 business analysis queries sequentially in PowerShell:
```powershell
Get-ChildItem sql/queries/q*.sql | Sort-Object Name | ForEach-Object {
    Write-Host "=== Running $($_.Name) ===" -ForegroundColor Cyan
    & $psql -U postgres -d crm_database -f $_.FullName
}
```

---

## 2. Cleaning & View Scripts Reference

| Script | Purpose |
| :--- | :--- |
| [database/clean_raw_data.py](../database/clean_raw_data.py) | Cleans `data/raw/*.csv` into `data/cleaned/*.csv` without modifying raw data. |
| [sql/cleaning/01_clean_staging_to_production.sql](../sql/cleaning/01_clean_staging_to_production.sql) | Pure PostgreSQL ETL script cleaning `raw_staging` into `public` tables with customer ID remapping. |
| [sql/cleaning/02_import_cleaned_csv.sql](../sql/cleaning/02_import_cleaned_csv.sql) | Imports `data/cleaned/*.csv` via `\copy`, resets sequences, and runs orphan/FK checks. |
| [sql/views/01_powerbi_analytical_views.sql](../sql/views/01_powerbi_analytical_views.sql) | Creates 7 reusable views (`vw_customer_360`, `vw_sales_fact`, `vw_monthly_revenue_summary`, `vw_state_performance`, `vw_product_category_performance`, `vw_payment_reconciliation`, `vw_customer_interactions_summary`). |

---

## 3. Business Analysis Queries (`sql/queries/q01` – `q20`)

| # | File | Business Question | Key SQL Concepts Demonstrated |
| :---: | :--- | :--- | :--- |
| 1 | `q01_total_customers.sql` | Total customers & active vs non-buying split | CTE, `LEFT JOIN`, `CASE`, `COUNT FILTER` |
| 2 | `q02_customers_by_state.sql` | Total customers by Indian state & UT | `GROUP BY`, `RANK() OVER`, `SUM() OVER ()`, `AVG` |
| 3 | `q03_top_10_cities_customers.sql` | Top 10 cities by customer count | CTE, `LEFT JOIN`, `DENSE_RANK()`, `CASE`, `LIMIT` |
| 4 | `q04_total_revenue_generated.sql` | Gross vs net realized revenue & settled payments | `CASE`, `SUM`, Scalar Subquery |
| 5 | `q05_monthly_revenue_analysis.sql` | Monthly revenue, MoM growth %, cumulative revenue | `DATE_TRUNC`, `TO_CHAR`, CTE, `LAG()`, `SUM() OVER` |
| 6 | `q06_yearly_revenue_analysis.sql` | Yearly revenue, order volume, AOV & YoY growth % | `EXTRACT(YEAR ...)`, CTE, `LAG()` |
| 7 | `q07_top_10_best_selling_products.sql` | Top 10 best-selling products by units & revenue | Multi-table `JOIN`, `GROUP BY`, `RANK() OVER` |
| 8 | `q08_revenue_by_product_category.sql` | Revenue & % share by product category | `JOIN`, `GROUP BY`, `HAVING`, `SUM() OVER ()` |
| 9 | `q09_order_status_distribution.sql` | Order counts, % share & value by status | `GROUP BY`, `CASE`, `SUM() OVER ()` |
| 10 | `q10_payment_method_distribution.sql` | Orders & payment success rate per method | Multi-CTE, `LEFT JOIN`, `COUNT FILTER`, `SUM() OVER ()` |
| 11 | `q11_successful_vs_failed_payments.sql` | Payment outcomes & retry recovery count | CTE, `HAVING`, Subquery, `CASE`, `SUM() OVER ()` |
| 12 | `q12_average_order_value.sql` | Overall, realized, and segment-level AOV | CTE, `JOIN`, `UNION ALL`, `AVG`, `MIN`, `MAX` |
| 13 | `q13_repeat_vs_new_customers.sql` | Repeat vs one-time vs non-buying customers | Nested CTEs, `LEFT JOIN`, `CASE`, `SUM() OVER ()` |
| 14 | `q14_customer_purchase_frequency.sql` | Order frequency buckets & repurchase interval | `LAG()`, Date subtraction, `CASE`, `GROUP BY`, `HAVING` |
| 15 | `q15_top_10_highest_spending_customers.sql` | Top 10 highest-spending customers | CTE, `JOIN`, `DENSE_RANK()`, `LIMIT` |
| 16 | `q16_customer_segmentation.sql` | Behavioral RFM-style tiering & spend quartiles | Nested CTEs, `NTILE(4)`, `CASE`, `COUNT FILTER` |
| 17 | `q17_customer_registration_trends.sql` | Monthly registration trends & cumulative growth | `DATE_TRUNC`, `TO_CHAR`, `LAG()`, `SUM() OVER` |
| 18 | `q18_customer_retention_analysis.sql` | Yearly cohort conversion & repeat retention rate | CTE, `EXTRACT`, `LEFT JOIN`, Date subtraction, `CASE` |
| 19 | `q19_revenue_by_customer_segment.sql` | Revenue, ARPU & % share per customer segment | `LEFT JOIN`, `GROUP BY`, `HAVING`, `SUM() OVER ()` |
| 20 | `q20_customer_interaction_analysis.sql` | Interactions by type/channel vs customer spend | CTE, `LEFT JOIN`, `GROUP BY`, `SUM() OVER ()` |
