-- ============================================================================
-- Raw Data Quality Audit Queries (Run against raw_staging schema)
-- Use this script to inspect the seeded data quality issues before Step 2.
-- ============================================================================

-- 1. Row counts per raw table
SELECT 'customers_raw' AS table_name, COUNT(*) AS total_rows FROM raw_staging.customers_raw
UNION ALL SELECT 'products_raw', COUNT(*) FROM raw_staging.products_raw
UNION ALL SELECT 'orders_raw', COUNT(*) FROM raw_staging.orders_raw
UNION ALL SELECT 'order_items_raw', COUNT(*) FROM raw_staging.order_items_raw
UNION ALL SELECT 'payments_raw', COUNT(*) FROM raw_staging.payments_raw
UNION ALL SELECT 'customer_interactions_raw', COUNT(*) FROM raw_staging.customer_interactions_raw;

-- 2. Missing values in customers_raw
SELECT
    COUNT(*) FILTER (WHERE NULLIF(TRIM(first_name), '') IS NULL) AS missing_first_name,
    COUNT(*) FILTER (WHERE NULLIF(TRIM(last_name), '') IS NULL)  AS missing_last_name,
    COUNT(*) FILTER (WHERE NULLIF(TRIM(gender), '') IS NULL)     AS missing_gender,
    COUNT(*) FILTER (WHERE NULLIF(TRIM(age), '') IS NULL)        AS missing_age,
    COUNT(*) FILTER (WHERE NULLIF(TRIM(email), '') IS NULL)      AS missing_email,
    COUNT(*) FILTER (WHERE NULLIF(TRIM(phone), '') IS NULL)      AS missing_phone,
    COUNT(*) FILTER (WHERE NULLIF(TRIM(city), '') IS NULL)       AS missing_city,
    COUNT(*) FILTER (WHERE NULLIF(TRIM(pincode), '') IS NULL)    AS missing_pincode
FROM raw_staging.customers_raw;

-- 3. Duplicate customer records (exact duplicate customer_id OR duplicate email/phone)
SELECT 'Duplicate customer_id rows' AS check_name,
       COUNT(*) - COUNT(DISTINCT customer_id) AS issue_count
FROM raw_staging.customers_raw
UNION ALL
SELECT 'Duplicate normalized email rows',
       COUNT(*) - COUNT(DISTINCT LOWER(TRIM(email)))
FROM raw_staging.customers_raw
WHERE NULLIF(TRIM(email), '') IS NOT NULL
UNION ALL
SELECT 'Duplicate normalized phone rows',
       COUNT(*) - COUNT(DISTINCT REGEXP_REPLACE(TRIM(phone), '\s+', '', 'g'))
FROM raw_staging.customers_raw
WHERE NULLIF(TRIM(phone), '') IS NOT NULL;

-- 4. Extra leading/trailing or multiple internal spaces in names/cities
SELECT COUNT(*) AS rows_with_extra_spaces
FROM raw_staging.customers_raw
WHERE first_name <> TRIM(first_name)
   OR last_name <> TRIM(last_name)
   OR city <> TRIM(city)
   OR first_name ~ '\s{2,}'
   OR city ~ '\s{2,}';

-- 5. Inconsistent capitalisation in gender, state, or customer_segment
SELECT DISTINCT gender
FROM raw_staging.customers_raw
ORDER BY gender;

SELECT DISTINCT customer_segment
FROM raw_staging.customers_raw
ORDER BY customer_segment;

-- 6. Invalid email formats
SELECT COUNT(*) AS invalid_emails
FROM raw_staging.customers_raw
WHERE NULLIF(TRIM(email), '') IS NOT NULL
  AND TRIM(email) !~* '^[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}$';

-- 7. Invalid Indian mobile numbers (expected +91 followed by 10 digits starting with 6-9)
SELECT COUNT(*) AS invalid_phones
FROM raw_staging.customers_raw
WHERE NULLIF(TRIM(phone), '') IS NOT NULL
  AND TRIM(phone) !~ '^\+91[6-9][0-9]{9}$';

-- 8. Verify coverage across Indian States and Union Territories
SELECT COUNT(DISTINCT INITCAP(TRIM(state))) AS distinct_states_and_uts
FROM raw_staging.customers_raw
WHERE NULLIF(TRIM(state), '') IS NOT NULL;
