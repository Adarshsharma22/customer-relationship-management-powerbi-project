-- ============================================================================
-- Power BI Star Schema Views for crm_database
-- Connect to crm_database before running: \c crm_database
-- Provides clean Dimension and Fact views optimized for Power BI DirectQuery
-- or Import mode, supporting Date, State->City, Category->Product hierarchies.
-- ============================================================================

-- 1. Date Dimension View (Calendar 2020-01-01 through 2026-12-31)
CREATE OR REPLACE VIEW vw_dim_date AS
SELECT
    d::DATE AS date_key,
    EXTRACT(YEAR FROM d)::INTEGER AS year,
    'Q' || EXTRACT(QUARTER FROM d)::TEXT AS quarter,
    EXTRACT(QUARTER FROM d)::INTEGER AS quarter_number,
    EXTRACT(MONTH FROM d)::INTEGER AS month_number,
    TO_CHAR(d, 'FMMonth') AS month_name,
    TO_CHAR(d, 'Mon') AS month_short,
    TO_CHAR(d, 'YYYY-MM') AS year_month,
    (EXTRACT(YEAR FROM d)::INTEGER * 100 + EXTRACT(MONTH FROM d)::INTEGER) AS year_month_sort,
    EXTRACT(WEEK FROM d)::INTEGER AS week_of_year,
    EXTRACT(ISODOW FROM d)::INTEGER AS day_of_week_num,
    TO_CHAR(d, 'FMDay') AS day_name,
    CASE WHEN EXTRACT(ISODOW FROM d) IN (6, 7) THEN TRUE ELSE FALSE END AS is_weekend,
    CASE
        WHEN EXTRACT(MONTH FROM d) >= 4
            THEN 'FY ' || EXTRACT(YEAR FROM d)::TEXT || '-' || RIGHT((EXTRACT(YEAR FROM d) + 1)::TEXT, 2)
        ELSE 'FY ' || (EXTRACT(YEAR FROM d) - 1)::TEXT || '-' || RIGHT(EXTRACT(YEAR FROM d)::TEXT, 2)
    END AS indian_financial_year
FROM GENERATE_SERIES('2020-01-01'::DATE, '2026-12-31'::DATE, INTERVAL '1 day') AS d;

-- 2. Customer Dimension View (with Indian Region, Age Group, and Hierarchy fields)
CREATE OR REPLACE VIEW vw_dim_customers AS
SELECT
    customer_id,
    first_name || ' ' || last_name AS full_name,
    gender,
    age,
    CASE
        WHEN age IS NULL THEN 'Unknown'
        WHEN age BETWEEN 18 AND 25 THEN '18-25'
        WHEN age BETWEEN 26 AND 35 THEN '26-35'
        WHEN age BETWEEN 36 AND 50 THEN '36-50'
        ELSE '51+'
    END AS age_group,
    email,
    phone,
    state,
    city,
    city || ', ' || state AS city_state,
    pincode,
    CASE
        WHEN state IN ('Delhi', 'Haryana', 'Punjab', 'Chandigarh', 'Himachal Pradesh', 'Jammu and Kashmir', 'Ladakh', 'Rajasthan', 'Uttar Pradesh', 'Uttarakhand') THEN 'North India'
        WHEN state IN ('Andhra Pradesh', 'Karnataka', 'Kerala', 'Tamil Nadu', 'Telangana', 'Puducherry', 'Lakshadweep') THEN 'South India'
        WHEN state IN ('Gujarat', 'Maharashtra', 'Goa', 'Dadra and Nagar Haveli and Daman and Diu') THEN 'West India'
        WHEN state IN ('Bihar', 'Jharkhand', 'Odisha', 'West Bengal', 'Andaman and Nicobar Islands') THEN 'East India'
        WHEN state IN ('Madhya Pradesh', 'Chhattisgarh') THEN 'Central India'
        ELSE 'Northeast India'
    END AS indian_region,
    registration_date,
    DATE_TRUNC('month', registration_date)::DATE AS registration_month,
    customer_segment
FROM customers;

-- 3. Product Dimension View (with Price Tier Hierarchy)
CREATE OR REPLACE VIEW vw_dim_products AS
SELECT
    product_id,
    product_name,
    category,
    price AS catalog_price_inr,
    CASE
        WHEN price < 1000 THEN 'Budget (< ₹1,000)'
        WHEN price < 10000 THEN 'Mid-Range (₹1,000–₹9,999)'
        ELSE 'Premium (₹10,000+)'
    END AS price_tier
FROM products;

-- 4. Fact Orders View
CREATE OR REPLACE VIEW vw_fact_orders AS
SELECT
    order_id,
    customer_id,
    order_date,
    order_status,
    CASE
        WHEN order_status NOT IN ('Cancelled', 'Returned') THEN TRUE
        ELSE FALSE
    END AS is_realized_order,
    payment_method,
    total_amount
FROM orders;

-- 5. Fact Order Items View
CREATE OR REPLACE VIEW vw_fact_order_items AS
SELECT
    oi.order_item_id,
    oi.order_id,
    o.customer_id,
    oi.product_id,
    o.order_date,
    o.order_status,
    CASE
        WHEN o.order_status NOT IN ('Cancelled', 'Returned') THEN TRUE
        ELSE FALSE
    END AS is_realized_sale,
    oi.quantity,
    oi.unit_price,
    (oi.quantity * oi.unit_price)::NUMERIC(12, 2) AS line_total_inr
FROM order_items oi
JOIN orders o ON oi.order_id = o.order_id;

-- 6. Fact Payments View
CREATE OR REPLACE VIEW vw_fact_payments AS
SELECT
    p.payment_id,
    p.order_id,
    o.customer_id,
    p.payment_date,
    p.payment_method,
    p.payment_status,
    p.amount
FROM payments p
JOIN orders o ON p.order_id = o.order_id;

-- 7. Fact Customer Interactions View
CREATE OR REPLACE VIEW vw_fact_customer_interactions AS
SELECT
    interaction_id,
    customer_id,
    interaction_date,
    interaction_type,
    interaction_channel,
    remarks
FROM customer_interactions;
