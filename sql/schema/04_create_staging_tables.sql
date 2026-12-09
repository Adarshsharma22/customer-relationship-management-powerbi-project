-- ============================================================================
-- Step 4: Create Raw Staging Schema & Permissive Tables
-- Purpose: Load data/raw/*.csv files AS-IS into PostgreSQL without failing on
--          missing values, extra spaces, inconsistent casing, duplicates, or
--          invalid emails/phones. These tables are audited before Step 2 cleaning.
-- ============================================================================

CREATE SCHEMA IF NOT EXISTS raw_staging;

DROP TABLE IF EXISTS raw_staging.customer_interactions_raw;
DROP TABLE IF EXISTS raw_staging.payments_raw;
DROP TABLE IF EXISTS raw_staging.order_items_raw;
DROP TABLE IF EXISTS raw_staging.orders_raw;
DROP TABLE IF EXISTS raw_staging.products_raw;
DROP TABLE IF EXISTS raw_staging.customers_raw;

CREATE TABLE raw_staging.customers_raw (
    customer_id        TEXT,
    first_name         TEXT,
    last_name          TEXT,
    gender             TEXT,
    age                TEXT,
    email              TEXT,
    phone              TEXT,
    state              TEXT,
    city               TEXT,
    pincode            TEXT,
    registration_date  TEXT,
    customer_segment   TEXT
);

CREATE TABLE raw_staging.products_raw (
    product_id    TEXT,
    product_name  TEXT,
    category      TEXT,
    price         TEXT
);

CREATE TABLE raw_staging.orders_raw (
    order_id        TEXT,
    customer_id     TEXT,
    order_date      TEXT,
    order_status    TEXT,
    payment_method  TEXT,
    total_amount    TEXT
);

CREATE TABLE raw_staging.order_items_raw (
    order_item_id  TEXT,
    order_id       TEXT,
    product_id     TEXT,
    quantity       TEXT,
    unit_price     TEXT
);

CREATE TABLE raw_staging.payments_raw (
    payment_id      TEXT,
    order_id        TEXT,
    payment_date    TEXT,
    payment_method  TEXT,
    payment_status  TEXT,
    amount          TEXT
);

CREATE TABLE raw_staging.customer_interactions_raw (
    interaction_id       TEXT,
    customer_id          TEXT,
    interaction_date     TEXT,
    interaction_type     TEXT,
    interaction_channel  TEXT,
    remarks              TEXT
);
