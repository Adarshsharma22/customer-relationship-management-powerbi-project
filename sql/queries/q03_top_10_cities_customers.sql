-- ============================================================================
-- Question 3: Top 10 cities by customer count
-- Concepts: LEFT JOIN, GROUP BY, Window function (DENSE_RANK), CASE
-- ============================================================================

WITH city_metrics AS (
    SELECT
        c.city,
        c.state,
        COUNT(DISTINCT c.customer_id) AS total_customers,
        COUNT(DISTINCT o.order_id) AS total_orders,
        COALESCE(
            SUM(CASE WHEN o.order_status NOT IN ('Cancelled', 'Returned') THEN o.total_amount ELSE 0 END),
            0
        ) AS realized_revenue_inr
    FROM customers c
    LEFT JOIN orders o
        ON c.customer_id = o.customer_id
    GROUP BY c.city, c.state
)
SELECT
    DENSE_RANK() OVER (ORDER BY total_customers DESC) AS city_rank,
    city,
    state,
    total_customers,
    total_orders,
    realized_revenue_inr
FROM city_metrics
ORDER BY total_customers DESC, realized_revenue_inr DESC
LIMIT 10;
