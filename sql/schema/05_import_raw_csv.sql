-- ============================================================================
-- Step 5: Import Raw CSV Files into PostgreSQL (raw_staging schema)
-- Run from the project root directory using psql:
--   psql -U postgres -d crm_database -f sql/schema/05_import_raw_csv.sql
--
-- Note: \copy is a psql client-side command that uses relative paths from your
--       current working directory and does NOT require PostgreSQL superuser
--       filesystem permissions.
-- ============================================================================

TRUNCATE TABLE
    raw_staging.customer_interactions_raw,
    raw_staging.payments_raw,
    raw_staging.order_items_raw,
    raw_staging.orders_raw,
    raw_staging.products_raw,
    raw_staging.customers_raw;

\copy raw_staging.customers_raw FROM 'data/raw/customers_raw.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8');
\copy raw_staging.products_raw FROM 'data/raw/products_raw.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8');
\copy raw_staging.orders_raw FROM 'data/raw/orders_raw.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8');
\copy raw_staging.order_items_raw FROM 'data/raw/order_items_raw.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8');
\copy raw_staging.payments_raw FROM 'data/raw/payments_raw.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8');
\copy raw_staging.customer_interactions_raw FROM 'data/raw/customer_interactions_raw.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8');

-- Quick row-count verification
SELECT 'customers_raw' AS table_name, COUNT(*) AS row_count FROM raw_staging.customers_raw
UNION ALL
SELECT 'products_raw', COUNT(*) FROM raw_staging.products_raw
UNION ALL
SELECT 'orders_raw', COUNT(*) FROM raw_staging.orders_raw
UNION ALL
SELECT 'order_items_raw', COUNT(*) FROM raw_staging.order_items_raw
UNION ALL
SELECT 'payments_raw', COUNT(*) FROM raw_staging.payments_raw
UNION ALL
SELECT 'customer_interactions_raw', COUNT(*) FROM raw_staging.customer_interactions_raw;
