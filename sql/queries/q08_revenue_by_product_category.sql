-- ============================================================================
-- Question 8: Revenue by product category
-- Concepts: JOIN, GROUP BY, HAVING, Window function (SUM OVER)
-- ============================================================================

SELECT
    p.category,
    COUNT(DISTINCT p.product_id) AS active_skus,
    SUM(oi.quantity) AS total_units_sold,
    COUNT(DISTINCT oi.order_id) AS total_orders,
    SUM(oi.quantity * oi.unit_price) AS category_revenue_inr,
    ROUND(
        100.0 * SUM(oi.quantity * oi.unit_price)
        / SUM(SUM(oi.quantity * oi.unit_price)) OVER (),
        2
    ) AS revenue_share_pct,
    ROUND(AVG(oi.unit_price), 2) AS avg_selling_price_inr
FROM order_items oi
JOIN orders o
    ON oi.order_id = o.order_id
JOIN products p
    ON oi.product_id = p.product_id
WHERE o.order_status NOT IN ('Cancelled', 'Returned')
GROUP BY p.category
HAVING SUM(oi.quantity * oi.unit_price) > 0
ORDER BY category_revenue_inr DESC;
