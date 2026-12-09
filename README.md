# Customer Relationship Management (CRM) — PostgreSQL & Power BI Analytics

A complete end-to-end **CRM Data Engineering, PostgreSQL Warehousing, SQL Analysis, and Power BI BI** project built on synthetic Indian retail data covering all **28 Indian States and 8 Union Territories**.

---

## Project Structure

```text
Customer-Relationship-Management/
├── data/
│   ├── raw/                        # Original dirty raw CSVs (untouched)
│   └── cleaned/                    # Cleaned, deduplicated, integrity-verified CSVs
├── database/
│   ├── generate_raw_data.py        # Step 1: Reproducible Indian CRM dataset generator
│   ├── clean_raw_data.py           # Step 2: Cleaning, deduplication & ID remapping pipeline
│   └── README.md                   # Database & dataset guide
├── sql/
│   ├── schema/                     # Step 1: DB, tables, indexes, staging & raw CSV loader
│   ├── cleaning/                   # Step 2: SQL ETL cleaner & cleaned CSV importer
│   ├── queries/                    # Step 2: Raw audit + 20 business analysis SQL scripts (q01–q20)
│   └── views/                      # Step 2 & 3: Analytical views + Power BI Star Schema views
├── powerbi/
│   ├── crm_theme_light.json        # Executive Light Power BI Theme
│   ├── crm_theme_dark.json         # Executive Dark Power BI Theme
│   ├── postgresql_star_schema.pq   # Power Query M scripts for PostgreSQL views
│   └── dax_measures.dax            # Complete DAX measures library
└── documentation/
    ├── er_diagram.md               # Mermaid ER diagram
    ├── project_architecture.md     # Mermaid end-to-end architecture diagram
    ├── csv_import_guide.md         # PostgreSQL raw import guide
    ├── data_quality_report.md      # Raw vs cleaned audit report
    ├── business_insights_report.md # Detailed SQL business metrics
    ├── sql_queries_guide.md        # Guide to all 20 SQL analysis queries
    ├── dax_measures_guide.md       # Star schema relationships, hierarchies & DAX docs
    ├── powerbi_dashboard_guide.md  # Step-by-step Power BI build, refresh & .pbix guide
    └── business_insights_and_conclusions.md
```

---

## Key Highlights

- **Pan-India Coverage**: `5,050` unique customers across all **28 States & 8 Union Territories**, `1,050` products (INR), `10,500` orders, `21,999` line items, `10,774` payment attempts, and `5,500` interactions.
- **Verified Data Quality**: Merged `200` duplicate customer records while remapping `244` orders and `149` interactions so **0 orphan records** exist.
- **20 SQL Business Queries & 14 Views**: Covers CTEs, window functions, subqueries, `GROUP BY`/`HAVING`, `CASE`, date/time functions, and a Star Schema layer (`vw_dim_date`, `vw_dim_customers`, `vw_dim_products`, `vw_fact_*`).
- **Power BI Ready**: Includes Power Query M connectors, Light/Dark themes, 24 DAX measures, 4 dashboard page blueprints, interactive slicers, drill-through, and custom tooltips.

---

## Quick Start

1. **Setup PostgreSQL (`crm_database`) & Load Cleaned Data**: Follow [documentation/powerbi_dashboard_guide.md](documentation/powerbi_dashboard_guide.md#1-prerequisites-ensure-postgresql-is-loaded).
2. **Run SQL Analysis**: Follow [documentation/sql_queries_guide.md](documentation/sql_queries_guide.md).
3. **Open & Refresh in Power BI Desktop**: Follow [documentation/powerbi_dashboard_guide.md](documentation/powerbi_dashboard_guide.md#2-connect-postgresql-crm_database-to-power-bi-desktop) to connect to `localhost:5432/crm_database`, import the views, paste [powerbi/dax_measures.dax](powerbi/dax_measures.dax), apply [powerbi/crm_theme_light.json](powerbi/crm_theme_light.json), and save `powerbi/crm_dashboard.pbix`.
