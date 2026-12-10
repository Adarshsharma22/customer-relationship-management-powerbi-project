-- ============================================================================
-- Question 1: Total number of customers
-- Concepts: Aggregate functions, CTE, LEFT JOIN, CASE statement
-- Note: Active buyer counts are evaluated on realized orders (excluding
--       Cancelled/Returned) for consistency with q13, q14, q16, q18, and DAX.
-- ============================================================================

WITH customer_activity AS (
    SELECT
        c.customer_id,
        COUNT(o.order_id) AS total_orders_all,
        COUNT(o.order_id) FILTER (WHERE o.order_status NOT IN ('Cancelled', 'Returned')) AS realized_orders,
        CASE
            WHEN COUNT(o.order_id) FILTER (WHERE o.order_status NOT IN ('Cancelled', 'Returned')) > 0
                THEN 'Active Realized Buyer'
            WHEN COUNT(o.order_id) > 0
                THEN 'Only Cancelled / Returned Orders'
            ELSE 'Registered Without Orders'
        END AS buyer_status
    FROM customers c
    LEFT JOIN orders o
        ON c.customer_id = o.customer_id
    GROUP BY c.customer_id
)
SELECT
    COUNT(*) AS total_customers,
    COUNT(*) FILTER (WHERE realized_orders > 0) AS active_buying_customers,
    COUNT(*) FILTER (WHERE total_orders_all > 0) AS customers_with_any_order,
    COUNT(*) FILTER (WHERE realized_orders = 0) AS non_realized_customers,
    COUNT(*) FILTER (WHERE total_orders_all = 0) AS registered_without_orders,
    ROUND(
        100.0 * COUNT(*) FILTER (WHERE realized_orders > 0) / NULLIF(COUNT(*), 0),
        2
    ) AS active_buyer_pct
FROM customer_activity;
