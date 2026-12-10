# PostgreSQL CSV Import Guide (`crm_database`)

This guide explains how to create `crm_database` in PostgreSQL and load the raw Indian CRM CSV datasets from `data/raw/`.

> [!IMPORTANT]
> Because `data/raw/*.csv` intentionally contains realistic data quality issues (missing values, duplicate customer records, extra spaces, inconsistent capitalisation, invalid emails, and invalid mobile numbers), **load the raw CSV files into the `raw_staging` schema first**. The production tables in `public` enforce strict data quality constraints and are populated after Step 2 (Data Cleaning).

---

## Option 1: Using `psql` Command Line (Recommended)

Open a terminal (PowerShell on Windows, or bash/zsh on macOS/Linux) inside the project root folder `Customer-Relationship-Management`.

> **Windows Tip:** If `psql` is not in your system `PATH`, invoke it using its full path (for example: `"C:\Program Files\PostgreSQL\18\bin\psql.exe"`).

### 1. Create the Database
```powershell
psql -U postgres -f sql/schema/01_create_database.sql
```

### 2. Create Production Tables & Indexes
```powershell
psql -U postgres -d crm_database -f sql/schema/02_create_tables.sql
psql -U postgres -d crm_database -f sql/schema/03_create_indexes.sql
```

### 3. Create Raw Staging Tables & Import Raw CSVs
```powershell
psql -U postgres -d crm_database -f sql/schema/04_create_staging_tables.sql
psql -U postgres -d crm_database -f sql/schema/05_import_raw_csv.sql
```

### 4. Run the Raw Data Quality Audit
```powershell
psql -U postgres -d crm_database -f sql/queries/01_data_quality_audit.sql
```

---

## Option 2: Using pgAdmin 4 (GUI)

1. Open **pgAdmin 4** and connect to your local PostgreSQL server.
2. Right-click **Databases** -> **Create** -> **Database...** -> Name it `crm_database` (UTF8 encoding) and click **Save**.
3. Open **Query Tool** on `crm_database`:
   - Run `sql/schema/02_create_tables.sql`
   - Run `sql/schema/03_create_indexes.sql`
   - Run `sql/schema/04_create_staging_tables.sql`
4. Expand **crm_database -> Schemas -> raw_staging -> Tables**.
5. For each staging table (`customers_raw`, `products_raw`, `orders_raw`, `order_items_raw`, `payments_raw`, `customer_interactions_raw`):
   - Right-click the table -> **Import/Export Data...**
   - Toggle **Import**
   - Browse to the matching file in `data/raw/`
   - Format: `csv`
   - Encoding: `UTF8`
   - Options: **Header = ON**, **Delimiter = `,`**
   - Click **OK**.
6. Open `sql/queries/01_data_quality_audit.sql` in Query Tool and run it to inspect the seeded data quality issues.

---

## Option 3: Server-Side `COPY` Command (PostgreSQL Superuser)

If running `COPY` directly inside a SQL script instead of `psql`'s `\copy`, use absolute file paths and ensure the PostgreSQL service account has read access to `data/raw/`:

```sql
COPY raw_staging.customers_raw
FROM 'C:/path/to/Customer-Relationship-Management/data/raw/customers_raw.csv'
WITH (FORMAT csv, HEADER true, ENCODING 'UTF8');
```
