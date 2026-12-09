# Project Architecture Diagram

End-to-end data pipeline from synthetic Indian CRM data generation to PostgreSQL storage, SQL analysis, and Power BI Business Intelligence.

```mermaid
flowchart LR
    subgraph S1["Step 1: Generation & Staging"]
        GEN["Python Generator<br/>database/generate_raw_data.py"] --> RAW["Raw CSVs (Dirty Data)<br/>data/raw/*.csv"]
        RAW --> STAGE["PostgreSQL Staging<br/>raw_staging.*_raw"]
    end

    subgraph S2["Step 2: Cleaning, Warehouse & SQL Analysis"]
        RAW --> CLEANPY["Python Cleaning Pipeline<br/>database/clean_raw_data.py"]
        CLEANPY --> CLEANCSV["Cleaned CSVs<br/>data/cleaned/*.csv"]
        STAGE --> CLEANSQL["SQL Cleaning ETL<br/>sql/cleaning/01_clean_staging_to_production.sql"]
        CLEANCSV --> LOADSQL["SQL Loader<br/>sql/cleaning/02_import_cleaned_csv.sql"]
        CLEANSQL --> PG[("PostgreSQL 18<br/>crm_database<br/>6 Normalized Tables + Indexes")]
        LOADSQL --> PG
        PG --> QUERIES["20 SQL Business Queries<br/>sql/queries/q01..q20"]
        PG --> VIEWS["Star Schema Views<br/>sql/views/02_powerbi_star_schema_views.sql"]
    end

    subgraph S3["Step 3: Power BI Semantic Model & Dashboards"]
        VIEWS --> PQ["Power Query Connector<br/>powerbi/postgresql_star_schema.pq"]
        PQ --> MODEL["Power BI Star Model<br/>Hierarchies + DAX Measures"]
        THEME["CRM Theme JSON<br/>powerbi/crm_theme_light.json"] --> MODEL
        MODEL --> D1["Dashboard 1:<br/>CRM Overview"]
        MODEL --> D2["Dashboard 2:<br/>Indian Customer Analysis"]
        MODEL --> D3["Dashboard 3:<br/>Sales & Revenue Analysis"]
        MODEL --> D4["Dashboard 4:<br/>Behaviour & Retention"]
    end
```
