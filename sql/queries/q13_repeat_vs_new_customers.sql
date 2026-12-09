-- ============================================================================
-- Question 13: Repeat customers versus new (one-time) customers
-- Concepts: CTE, LEFT JOIN, GROUP BY, CASE statement, Window function
-- Note: Evaluated on realized orders (excluding Cancelled/Returned) so that
--       cancelled/returned orders never inflate repeat-customer retention metrics.
-- ============================================================================

WITH customer_order_counts AS (
    SELECT
        c.customer_id,
        COUNT(o.order_id) FILTER (WHERE o.order_status NOT IN ('Cancelled', 'Returned')) AS realized_order_count,
        COALESCE(
            SUM(o.total_amount) FILTER (WHERE o.order_status NOT IN ('Cancelled', 'Returned')),
            0
        ) AS realized_spend_inr
    FROM customers c
    LEFT JOIN orders o
        ON c.customer_id = o.customer_id
    GROUP BY c.customer_id
),
classified AS (
    SELECT
        customer_id,
        realized_order_count,
        realized_spend_inr,
        CASE
            WHEN realized_order_count = 0 THEN 'No Realized Orders'
            WHEN realized_order_count = 1 THEN 'New / One-Time Buyer'
            ELSE 'Repeat Customer (2+ Orders)'
        END AS customer_type
    FROM customer_order_counts
)
SELECT
    customer_type,
    COUNT(customer_id) AS customer_count,
    ROUND(100.0 * COUNT(customer_id) / SUM(COUNT(customer_id)) OVER (), 2) AS customer_share_pct,
    SUM(realized_order_count) AS total_realized_orders,
    SUM(realized_spend_inr) AS total_revenue_inr,
    ROUND(AVG(realized_spend_inr), 2) AS avg_ltv_inr
FROM classified
GROUP BY customer_type
ORDER BY total_revenue_inr DESC;
