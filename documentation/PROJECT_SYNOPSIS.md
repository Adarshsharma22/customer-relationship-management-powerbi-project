# Project Synopsis: Customer Relationship Management (CRM) – Sales Data Analysis

---

## 1. Title of the Project
**Customer Relationship Management (CRM) – Sales Data Analysis**

---

## 2. Introduction & Background
Modern retail and distribution businesses generate high volumes of customer and sales transactions across regions, channels, and time periods. Without structured data engineering and visual analytics, decision-makers struggle to evaluate net profitability, regional performance, customer repeat purchasing behavior, and Domestic vs. Export channel contributions.

This project implements an end-to-end **CRM Data Engineering and Business Intelligence** pipeline using **PostgreSQL**, **Python**, **CSV**, and **Microsoft Power BI Desktop**. Built around a streamlined **single flat table (`customer_sales`)**, the system ingests, validates, stores, and visualizes **1,800 sales transactions** across **720 unique customers** spanning **all 28 Indian States and 8 Union Territories (2023–2026)**.

---

## 3. Problem Statement
Sales teams and business managers often face fragmented spreadsheets, inconsistent regional/date formatting, missing values, and slow manual reporting. Specifically:
- Difficulty tracking true net profit (`revenue - cost`) and profit margins alongside gross sales.
- Lack of standardized Indian geographic hierarchies across all 36 States and Union Territories.
- Limited visibility into Domestic vs. Export sales contribution (in standardized INR-equivalent terms).
- Absence of interactive self-service dashboards to identify top-performing customers, repeat buyers, and seasonal trends.

---

## 4. Objectives
1. **Design a Single-Table CRM Database**: Create a validated PostgreSQL table (`customer_sales`) in `CRM-DB` enforcing primary keys, `NOT NULL` rules, `CHECK` constraints, and analytical indexes.
2. **Automate Data Generation, Cleaning & Export**: Build modular Python scripts (using `.env` configuration via `python-dotenv`) to generate synthetic pan-India data, validate business rules, load PostgreSQL, and export a clean Power BI-ready CSV.
3. **Ensure 100% Data Integrity**: Guarantee zero duplicate `transaction_id`s, zero missing fields, positive revenue/cost, exact `profit = revenue - cost`, exact `year`/`quarter`/`month` derivation from `date`, and balanced coverage (`20` unique customers per State/UT).
4. **Deliver Executive Power BI Dashboards**: Build interactive Power BI visualizations covering *Overall Sales & Profitability Analysis* and *Customer Insights & Behaviour Analysis* using consistent DAX measures.
5. **Document & Present Findings**: Provide complete technical documentation (data dictionary, validation reports, dashboard guide) and a 5-slide executive presentation (`.pptx` and `.pdf`).

---

## 5. Scope of the Project
- **Geographic Scope**: Pan-India coverage across all **28 States and 8 Union Territories** (`36` total), grouped into **5 regions** (`North`, `South`, `East`, `West`, `Central`), with **20 unique customers per State/UT** (`720` total).
- **Temporal Scope**: Multi-year transaction history from **`2023-01-01` to `2026-12-08`**.
- **Product & Channel Scope**: `40` synthetic products across `8` retail categories (`Electronics`, `Clothing`, `Home Appliances`, `Furniture`, `Grocery`, `Beauty and Personal Care`, `Sports and Fitness`, `Accessories`), segmented into `Domestic` and `Export` sales (all monetary figures in INR / INR equivalent).
- **Reporting Scope**: Direct CSV-backed Power BI Desktop reporting (`data/powerbi/customer_sales.csv`) for overall profitability, regional revenue, and customer-level insights.

---

## 6. Tools & Technologies Used

| Component | Technology / Tool | Role in Project |
| :--- | :--- | :--- |
| **Database Management** | PostgreSQL `18.6` (`CRM-DB`) | Stores single flat table `public.customer_sales` with `CHECK` constraints and 5 B-tree indexes. |
| **Data Engineering & Automation** | Python `3.13` (`psycopg`, `python-dotenv`) | Generates raw CSV, cleans/validates records, loads PostgreSQL via `COPY`, and exports Power BI CSV. |
| **Power BI Data Source** | Structured UTF-8 CSV (`data/powerbi/customer_sales.csv`) | Serves as the validated single-table flat source for Power BI Desktop. |
| **Data Visualization & BI** | Microsoft Power BI Desktop + DAX | Interactive KPI cards, time-series trends, regional/state breakdowns, and customer rankings. |
| **Presentation & Documentation** | `python-pptx`, `matplotlib`, Markdown | Produces the 5-slide `.pptx` / `.pdf` presentation and project documentation. |

---

## 7. System Architecture & Methodology

```text
python/generate_customer_sales.py  ──▶  data/raw/customer_sales_raw.csv
                                              │
                                              ▼
python/clean_customer_sales.py     ──▶  data/cleaned/customer_sales_cleaned.csv
                                              │
                                              ▼
python/load_customer_sales.py      ──▶  PostgreSQL (CRM-DB.public.customer_sales)
  (+ sql/01_create_customer_sales_table.sql)  │
                                              ▼
python/export_powerbi_csv.py       ──▶  data/powerbi/customer_sales.csv
                                              │
                                              ▼
                                        Power BI Desktop (DAX + 2 Dashboards)
```

1. **Data Generation**: Deterministically creates `1,800` transactions (`SEED = 42`) across `720` unique Indian customers with realistic pricing, margins, and `86` controlled loss transactions (`4.78%`).
2. **Validation & Cleaning**: Verifies `14` columns, zero missing/duplicate values, exact date derivations (`year`, `quarter`, `month`), and strict `profit = revenue - cost`.
3. **Database Loading**: Uses `.env` credentials via `database/db_config.py` (never hardcoded) to create `customer_sales` and bulk-load all `1,800` rows.
4. **Power BI Export & Modeling**: Exports `data/powerbi/customer_sales.csv`, reconciles totals (`₹0.00` variance vs. PostgreSQL), and applies single-table DAX measures (`powerbi/powerbi_dax_measures.dax`).

---

## 8. Database & Dataset Schema (`customer_sales`)

| # | Column | PostgreSQL Type | Description |
| :---: | :--- | :--- | :--- |
| 1 | `transaction_id` | `INTEGER` (`PK`) | Unique transaction ID (`1`–`1800`) |
| 2 | `customer_id` | `INTEGER` | Unique customer ID (`1`–`720`) |
| 3 | `customer_name` | `VARCHAR(120)` | Fictional Indian customer name |
| 4 | `state` | `VARCHAR(60)` | Indian State or Union Territory (`36` total) |
| 5 | `region` | `VARCHAR(20)` | `North`, `South`, `East`, `West`, or `Central` |
| 6 | `date` | `DATE` | Sales transaction date (`2023-01-01`–`2026-12-08`) |
| 7 | `product` | `VARCHAR(150)` | Product name (`40` SKUs across `8` categories) |
| 8 | `revenue` | `NUMERIC(12, 2)` | Selling amount in INR (`> 0`) |
| 9 | `cost` | `NUMERIC(12, 2)` | Cost amount in INR (`> 0`) |
| 10 | `profit` | `NUMERIC(12, 2)` | Net profit (`revenue - cost`) |
| 11 | `year` | `SMALLINT` | Year extracted from `date` |
| 12 | `quarter` | `CHAR(2)` | Quarter (`Q1`–`Q4`) derived from `date` |
| 13 | `month` | `VARCHAR(15)` | Full month name derived from `date` |
| 14 | `type_of_sale` | `VARCHAR(20)` | `Domestic` or `Export` (INR equivalent) |

---

## 9. Key Verified Results & Business Insights

| Metric | Verified Value |
| :--- | :--- |
| **Total Transactions** | **1,800** (`570` / `79.17%` of customers made repeat purchases) |
| **Unique Customers** | **720** (`20` per State/UT across all `36` States & UTs) |
| **Total Revenue** | **₹2,93,91,000.90** (`₹29.39M`) |
| **Total Cost** | **₹2,23,84,294.68** (`₹22.38M`) |
| **Total Profit** | **₹70,06,706.22** (`₹7.01M`) |
| **Overall Profit Margin** | **23.84%** |
| **Average Revenue / Transaction** | **₹16,328.33** (`Avg Profit / Txn`: **₹3,892.61**) |
| **Domestic vs. Export Revenue** | **Domestic:** ₹2,34,83,525.00 (**79.90%**) \| **Export:** ₹59,07,475.90 (**20.10%**) |
| **Regional Revenue Share** | **East:** 34.72% \| **North:** 29.23% \| **South:** 20.30% \| **West:** 10.20% \| **Central:** 5.55% |
| **Yearly Revenue Trend** | **2023:** ₹39.11L \| **2024:** ₹79.23L (`+102.58%`) \| **2025:** ₹89.24L (`+12.63%`) \| **2026** *(thru Dec 8)*: ₹86.32L |

---

## 10. Power BI Dashboards & Project Deliverables
- **Dashboard 1 — Overall Sales & Profitability Analysis**: KPI cards (`29.39M` Revenue, `22.38M` Cost, `7.01M` Profit, `23.84%` Margin), Monthly Revenue Trend, Revenue vs. Profit by Year, Revenue by Region, Domestic vs. Export Donut, States by Revenue, and Quarterly Revenue Analysis with Year/Quarter slicers.
- **Dashboard 2 — Customer Insights (Behaviour & Revenue Analysis)**: Customer summary table (ranked by revenue/profit), Customers by Region, Top Customers by Revenue, Customer Share by Type of Sale, and Customer Distribution by State.
- **Repository Deliverables**:
  - SQL & Python Pipeline: [sql/01_create_customer_sales_table.sql](../sql/01_create_customer_sales_table.sql), [database/db_config.py](../database/db_config.py), [python/](../python/)
  - Power BI Assets: [data/powerbi/customer_sales.csv](../data/powerbi/customer_sales.csv), [powerbi/powerbi_dax_measures.dax](../powerbi/powerbi_dax_measures.dax), themes (`powerbi/*.json`)
  - Documentation: [data_dictionary.md](data_dictionary.md), [dataset_summary_report.md](dataset_summary_report.md), [powerbi_validation_report.md](powerbi_validation_report.md), [powerbi_dashboard_guide.md](powerbi_dashboard_guide.md)
  - Executive Presentation: [CRM_Sales_Data_Analytics_Presentation.pptx](../CRM_Sales_Data_Analytics_Presentation.pptx) and [CRM_Sales_Data_Analytics_Presentation.pdf](../CRM_Sales_Data_Analytics_Presentation.pdf)

---

## 11. Conclusion & Future Scope
The **CRM – Sales Data Analysis** project demonstrates a clean, reproducible workflow from automated Python data generation and PostgreSQL constraint enforcement to Power BI executive reporting. Using a single validated flat table (`customer_sales`) simplifies Power BI modeling while preserving 100% financial and geographic accuracy across India.

**Future Enhancements:**
- Integrate live scheduled refreshes via PostgreSQL DirectQuery or automated ETL jobs.
- Add predictive customer churn scoring and customer lifetime value (CLV) forecasting in Python.
- Expand export analytics with multi-currency FX rate tracking alongside INR equivalents.
