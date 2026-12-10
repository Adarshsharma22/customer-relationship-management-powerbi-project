-- ============================================================================
-- Question 9: Order status distribution
-- Concepts: GROUP BY, CASE statement, Window function (SUM OVER)
-- ============================================================================

SELECT
    order_status,
    CASE
        WHEN order_status IN ('Completed', 'Shipped') THEN 'Fulfilled'
        WHEN order_status IN ('Processing', 'Pending') THEN 'In Progress'
        ELSE 'Lost / Reversed'
    END AS status_bucket,
    COUNT(order_id) AS order_count,
    ROUND(100.0 * COUNT(order_id) / SUM(COUNT(order_id)) OVER (), 2) AS order_share_pct,
    SUM(total_amount) AS total_order_value_inr,
    ROUND(AVG(total_amount), 2) AS avg_order_value_inr
FROM orders
GROUP BY order_status
ORDER BY order_count DESC;
