-- ============================================================================
-- Power BI Analytical Views for crm_database
-- Connect to crm_database before running: \c crm_database
-- Note: Views provide clean, pre-joined star-schema & summary datasets
--       ready for Step 3 Power BI reporting (without creating dashboards yet).
-- ============================================================================

-- 1. Customer 360 View (Demographics, Spend, Frequency, Recency, Interactions)
CREATE OR REPLACE VIEW vw_customer_360 AS
WITH order_agg AS (
    SELECT
        customer_id,
        COUNT(order_id) AS total_orders,
        COUNT(order_id) FILTER (WHERE order_status NOT IN ('Cancelled', 'Returned')) AS valid_orders,
        COALESCE(SUM(total_amount) FILTER (WHERE order_status NOT IN ('Cancelled', 'Returned')), 0) AS lifetime_revenue_inr,
        ROUND(AVG(total_amount) FILTER (WHERE order_status NOT IN ('Cancelled', 'Returned')), 2) AS avg_order_value_inr,
        MIN(order_date) AS first_order_date,
        MAX(order_date) AS last_order_date
    FROM orders
    GROUP BY customer_id
),
interaction_agg AS (
    SELECT
        customer_id,
        COUNT(interaction_id) AS total_interactions,
        COUNT(interaction_id) FILTER (WHERE interaction_type IN ('Complaint', 'Return Request')) AS negative_interactions,
        MAX(interaction_date) AS last_interaction_date
    FROM customer_interactions
    GROUP BY customer_id
)
SELECT
    c.customer_id,
    c.first_name || ' ' || c.last_name AS full_name,
    c.gender,
    c.age,
    CASE
        WHEN c.age IS NULL THEN 'Unknown'
        WHEN c.age BETWEEN 18 AND 25 THEN '18-25 (Gen Z)'
        WHEN c.age BETWEEN 26 AND 35 THEN '26-35 (Young Adult)'
        WHEN c.age BETWEEN 36 AND 50 THEN '36-50 (Mid Career)'
        ELSE '51+ (Senior)'
    END AS age_group,
    c.email,
    c.phone,
    c.state,
    c.city,
    c.pincode,
    c.registration_date,
    c.customer_segment,
    COALESCE(o.total_orders, 0) AS total_orders,
    COALESCE(o.valid_orders, 0) AS valid_orders,
    COALESCE(o.lifetime_revenue_inr, 0) AS lifetime_revenue_inr,
    COALESCE(o.avg_order_value_inr, 0) AS avg_order_value_inr,
    o.first_order_date,
    o.last_order_date,
    CASE
        WHEN COALESCE(o.valid_orders, 0) = 0 THEN 'No Orders'
        WHEN o.valid_orders = 1 THEN 'One-Time Buyer'
        ELSE 'Repeat Buyer'
    END AS buyer_lifecycle_stage,
    COALESCE(i.total_interactions, 0) AS total_interactions,
    COALESCE(i.negative_interactions, 0) AS negative_interactions,
    i.last_interaction_date
FROM customers c
LEFT JOIN order_agg o ON c.customer_id = o.customer_id
LEFT JOIN interaction_agg i ON c.customer_id = i.customer_id;

-- 2. Granular Sales Fact View (Star-Schema Fact for Power BI)
CREATE OR REPLACE VIEW vw_sales_fact AS
SELECT
    oi.order_item_id,
    o.order_id,
    o.order_date,
    DATE_TRUNC('month', o.order_date)::DATE AS order_month,
    EXTRACT(YEAR FROM o.order_date)::INTEGER AS order_year,
    o.order_status,
    CASE
        WHEN o.order_status NOT IN ('Cancelled', 'Returned') THEN TRUE
        ELSE FALSE
    END AS is_realized_sale,
    o.payment_method,
    c.customer_id,
    c.state,
    c.city,
    c.customer_segment,
    c.gender,
    p.product_id,
    p.product_name,
    p.category,
    oi.quantity,
    oi.unit_price,
    (oi.quantity * oi.unit_price)::NUMERIC(12, 2) AS line_total_inr
FROM order_items oi
JOIN orders o ON oi.order_id = o.order_id
JOIN customers c ON o.customer_id = c.customer_id
JOIN products p ON oi.product_id = p.product_id;

-- 3. Monthly Revenue & MoM Growth Summary View
CREATE OR REPLACE VIEW vw_monthly_revenue_summary AS
WITH monthly AS (
    SELECT
        DATE_TRUNC('month', order_date)::DATE AS month_start,
        COUNT(DISTINCT order_id) AS total_orders,
        COUNT(DISTINCT customer_id) AS active_buyers,
        SUM(total_amount) AS realized_revenue_inr,
        ROUND(AVG(total_amount), 2) AS avg_order_value_inr
    FROM orders
    WHERE order_status NOT IN ('Cancelled', 'Returned')
    GROUP BY DATE_TRUNC('month', order_date)::DATE
)
SELECT
    month_start,
    TO_CHAR(month_start, 'YYYY-MM') AS year_month,
    total_orders,
    active_buyers,
    realized_revenue_inr,
    avg_order_value_inr,
    LAG(realized_revenue_inr) OVER (ORDER BY month_start) AS prev_month_revenue_inr,
    ROUND(
        100.0 * (realized_revenue_inr - LAG(realized_revenue_inr) OVER (ORDER BY month_start))
        / NULLIF(LAG(realized_revenue_inr) OVER (ORDER BY month_start), 0),
        2
    ) AS mom_growth_pct
FROM monthly;

-- 4. Indian State & UT Performance View
CREATE OR REPLACE VIEW vw_state_performance AS
SELECT
    c.state,
    COUNT(DISTINCT c.customer_id) AS total_customers,
    COUNT(DISTINCT o.order_id) AS total_orders,
    COUNT(DISTINCT o.order_id) FILTER (WHERE o.order_status NOT IN ('Cancelled', 'Returned')) AS valid_orders,
    COALESCE(SUM(o.total_amount) FILTER (WHERE o.order_status NOT IN ('Cancelled', 'Returned')), 0) AS realized_revenue_inr,
    ROUND(AVG(o.total_amount) FILTER (WHERE o.order_status NOT IN ('Cancelled', 'Returned')), 2) AS avg_order_value_inr
FROM customers c
LEFT JOIN orders o ON c.customer_id = o.customer_id
GROUP BY c.state;

-- 5. Product & Category Performance View
CREATE OR REPLACE VIEW vw_product_category_performance AS
SELECT
    p.product_id,
    p.product_name,
    p.category,
    p.price AS catalog_price_inr,
    COALESCE(SUM(oi.quantity) FILTER (WHERE o.order_status NOT IN ('Cancelled', 'Returned')), 0) AS units_sold,
    COUNT(DISTINCT oi.order_id) FILTER (WHERE o.order_status NOT IN ('Cancelled', 'Returned')) AS order_count,
    COALESCE(SUM(oi.quantity * oi.unit_price) FILTER (WHERE o.order_status NOT IN ('Cancelled', 'Returned')), 0) AS realized_revenue_inr
FROM products p
LEFT JOIN order_items oi ON p.product_id = oi.product_id
LEFT JOIN orders o ON oi.order_id = o.order_id
GROUP BY p.product_id, p.product_name, p.category, p.price;

-- 6. Payment Reconciliation View
CREATE OR REPLACE VIEW vw_payment_reconciliation AS
SELECT
    p.payment_id,
    p.order_id,
    o.customer_id,
    p.payment_date,
    p.payment_method,
    p.payment_status,
    p.amount,
    o.order_status,
    o.total_amount AS order_total_amount
FROM payments p
JOIN orders o ON p.order_id = o.order_id;

-- 7. Customer Interactions Summary View
CREATE OR REPLACE VIEW vw_customer_interactions_summary AS
SELECT
    ci.interaction_id,
    ci.interaction_date,
    DATE_TRUNC('month', ci.interaction_date)::DATE AS interaction_month,
    ci.interaction_type,
    ci.interaction_channel,
    ci.remarks,
    c.customer_id,
    c.state,
    c.city,
    c.customer_segment
FROM customer_interactions ci
JOIN customers c ON ci.customer_id = c.customer_id;
