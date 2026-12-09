-- ============================================================================
-- Question 1: Total number of customers
-- Concepts: Aggregate functions, CTE, LEFT JOIN, CASE statement
-- ============================================================================

WITH customer_activity AS (
    SELECT
        c.customer_id,
        COUNT(o.order_id) AS total_orders,
        CASE
            WHEN COUNT(o.order_id) > 0 THEN 'Active Buyer'
            ELSE 'Registered Without Orders'
        END AS buyer_status
    FROM customers c
    LEFT JOIN orders o
        ON c.customer_id = o.customer_id
    GROUP BY c.customer_id
)
SELECT
    COUNT(*) AS total_customers,
    COUNT(*) FILTER (WHERE buyer_status = 'Active Buyer') AS active_buying_customers,
    COUNT(*) FILTER (WHERE buyer_status = 'Registered Without Orders') AS non_buying_customers,
    ROUND(
        100.0 * COUNT(*) FILTER (WHERE buyer_status = 'Active Buyer') / NULLIF(COUNT(*), 0),
        2
    ) AS active_buyer_pct
FROM customer_activity;
