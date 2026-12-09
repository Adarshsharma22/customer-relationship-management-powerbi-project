-- ============================================================================
-- Question 19: Revenue by customer segment
-- Concepts: LEFT JOIN, GROUP BY, HAVING, Window function (SUM OVER)
-- ============================================================================

SELECT
    c.customer_segment,
    COUNT(DISTINCT c.customer_id) AS total_customers,
    COUNT(DISTINCT o.order_id) FILTER (WHERE o.order_status NOT IN ('Cancelled', 'Returned')) AS valid_orders,
    COALESCE(SUM(o.total_amount) FILTER (WHERE o.order_status NOT IN ('Cancelled', 'Returned')), 0) AS realized_revenue_inr,
    ROUND(
        100.0 * COALESCE(SUM(o.total_amount) FILTER (WHERE o.order_status NOT IN ('Cancelled', 'Returned')), 0)
        / NULLIF(SUM(COALESCE(SUM(o.total_amount) FILTER (WHERE o.order_status NOT IN ('Cancelled', 'Returned')), 0)) OVER (), 0),
        2
    ) AS revenue_share_pct,
    ROUND(
        COALESCE(SUM(o.total_amount) FILTER (WHERE o.order_status NOT IN ('Cancelled', 'Returned')), 0)
        / NULLIF(COUNT(DISTINCT c.customer_id), 0),
        2
    ) AS revenue_per_customer_inr
FROM customers c
LEFT JOIN orders o
    ON c.customer_id = o.customer_id
GROUP BY c.customer_segment
HAVING COUNT(DISTINCT c.customer_id) > 0
ORDER BY realized_revenue_inr DESC;
