# Single-Table CRM Dataset Summary & Validation Report (Step 2)

**Database:** `CRM-DB` (`PostgreSQL 18.6`)  
**Table:** `public.customer_sales`  
**CSV Outputs:** `data/raw/customer_sales_raw.csv`, `data/cleaned/customer_sales_cleaned.csv`, `data/powerbi/customer_sales.csv`

---

## 1. Executive Summary

| Metric | Verified Value |
| :--- | :--- |
| **Total Transactions** | **1,800** (`transaction_id` `1`–`1800`) |
| **Unique Customers** | **720** (`20` unique customers per State/UT) |
| **Repeat-Purchase Customers (2+ txns)** | **570** (`79.17%` of customer base) |
| **Geographic Coverage** | **36** (All 28 States + 8 Union Territories) |
| **Total Revenue (INR)** | **₹2,93,91,000.90** |
| **Total Cost (INR)** | **₹2,23,84,294.68** |
| **Total Profit (INR)** | **₹70,06,706.22** (`23.84%` overall profit margin) |
| **Loss-Making Transactions (`profit < 0`)** | **86** (`4.78%`, clearance discounts / export freight surges) |
| **Date Range** | `2023-01-01` through `2026-12-08` |

> **Export Currency Convention:** Export sales (`318` transactions, `17.67%`) are converted and stored in **INR equivalent** so revenue, cost, and profit aggregate consistently across `Domestic` and `Export` channels.

---

## 2. Regional Breakdown

| Region | States / UTs | Unique Customers | Transactions | Revenue (INR) | Cost (INR) | Profit (INR) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **East** | 13 | 260 | 642 | ₹1,02,03,821.58 | ₹76,98,083.83 | ₹25,05,737.75 |
| **North** | 10 | 200 | 515 | ₹85,91,935.69 | ₹64,81,229.17 | ₹21,10,706.52 |
| **South** | 7 | 140 | 348 | ₹59,66,646.99 | ₹46,14,094.42 | ₹13,52,552.57 |
| **West** | 4 | 80 | 193 | ₹29,98,785.55 | ₹23,03,334.28 | ₹6,95,451.27 |
| **Central** | 2 | 40 | 102 | ₹16,29,811.09 | ₹12,87,552.98 | ₹3,42,258.11 |
| **Total** | **36** | **720** | **1,800** | **₹2,93,91,000.90** | **₹2,23,84,294.68** | **₹70,06,706.22** |

---

## 3. Yearly Performance (`2023`–`2026`)

| Year | Transactions | Active Customers | Revenue (INR) | Cost (INR) | Profit (INR) |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **2023** | 270 | 224 | ₹39,11,274.02 | ₹29,21,021.10 | ₹9,90,252.92 |
| **2024** | 415 | 327 | ₹79,23,266.79 | ₹60,65,091.50 | ₹18,58,175.29 |
| **2025** | 525 | 385 | ₹89,24,371.22 | ₹67,66,324.02 | ₹21,58,047.20 |
| **2026** *(thru Dec 8)* | 590 | 436 | ₹86,32,088.87 | ₹66,31,858.06 | ₹20,00,230.81 |

---

## 4. Domestic vs. Export Split

| Type of Sale | Transactions | Share % | Revenue (INR Equivalent) | Cost (INR Equivalent) | Profit (INR Equivalent) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Domestic** | 1,482 | 82.33% | ₹2,34,83,525.00 | ₹1,82,11,496.14 | ₹52,72,028.86 |
| **Export** | 318 | 17.67% | ₹59,07,475.90 | ₹41,72,798.54 | ₹17,34,677.36 |

---

## 5. Top 5 Products by Revenue

| Rank | Product | Transactions | Revenue (INR) | Profit (INR) |
| :---: | :--- | :---: | :---: | :---: |
| 1 | `Voltas 1.5 Ton Split Inverter AC` | 52 | ₹36,39,680.99 | ₹5,68,796.15 |
| 2 | `LG Front Load Washing Machine` | 53 | ₹31,88,582.68 | ₹5,86,981.27 |
| 3 | `Samsung 43-inch 4K Smart TV` | 48 | ₹30,40,997.04 | ₹5,30,928.51 |
| 4 | `Sheesham Wood 4-Seater Dining Set` | 33 | ₹17,94,277.72 | ₹4,70,149.61 |
| 5 | `Upholstered Queen Bed Frame` | 43 | ₹17,36,224.04 | ₹4,23,960.99 |

---

## 6. Automated Validation Results

| Validation Check | Result | Status |
| :--- | :--- | :---: |
| Active tables in `CRM-DB` (`public`) | `1` (`customer_sales` only) | **PASS** |
| Active views in `CRM-DB` (`public`) | `0` | **PASS** |
| Total unique customers | `720` | **PASS** |
| Customers per state/UT (`min` / `max`) | `20` / `20` across all `36` states & UTs | **PASS** |
| Duplicate `transaction_id` values | `0` | **PASS** |
| Missing mandatory fields | `0` | **PASS** |
| Negative/zero `revenue` or `cost` | `0` | **PASS** |
| `profit <> revenue - cost` | `0` | **PASS** |
| `date` vs `year` / `quarter` / `month` mismatch | `0` | **PASS** |
| Invalid `region` or `type_of_sale` | `0` | **PASS** |
| Reconciliation across Raw CSV, Cleaned CSV, PostgreSQL, and Power BI CSV | Exact match (`1,800` rows, `₹2,93,91,000.90` revenue, `₹2,23,84,294.68` cost, `₹70,06,706.22` profit) | **PASS** |
