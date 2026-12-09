-- ============================================================================
-- Question 12: Average order value (AOV)
-- Concepts: CTE, JOIN, Aggregate functions, CASE statement
-- ============================================================================

WITH order_enriched AS (
    SELECT
        o.order_id,
        o.customer_id,
        c.customer_segment,
        o.payment_method,
        o.order_status,
        o.total_amount
    FROM orders o
    JOIN customers c
        ON o.customer_id = c.customer_id
)
SELECT
    'Overall (All Orders)' AS scope,
    COUNT(order_id) AS order_count,
    SUM(total_amount) AS total_value_inr,
    ROUND(AVG(total_amount), 2) AS avg_order_value_inr,
    MIN(total_amount) AS min_order_value_inr,
    MAX(total_amount) AS max_order_value_inr
FROM order_enriched
UNION ALL
SELECT
    'Realized Orders (Excl. Cancelled/Returned)',
    COUNT(order_id),
    SUM(total_amount),
    ROUND(AVG(total_amount), 2),
    MIN(total_amount),
    MAX(total_amount)
FROM order_enriched
WHERE order_status NOT IN ('Cancelled', 'Returned')
UNION ALL
SELECT
    'Segment: ' || customer_segment,
    COUNT(order_id),
    SUM(total_amount),
    ROUND(AVG(total_amount), 2),
    MIN(total_amount),
    MAX(total_amount)
FROM order_enriched
WHERE order_status NOT IN ('Cancelled', 'Returned')
GROUP BY customer_segment
ORDER BY scope;
