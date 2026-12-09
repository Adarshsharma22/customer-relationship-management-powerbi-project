-- ============================================================================
-- Question 7: Top 10 best-selling products
-- Concepts: Multi-table JOIN, GROUP BY, Window function (RANK)
-- ============================================================================

SELECT
    RANK() OVER (ORDER BY SUM(oi.quantity) DESC, SUM(oi.quantity * oi.unit_price) DESC) AS product_rank,
    p.product_id,
    p.product_name,
    p.category,
    p.price AS catalog_price_inr,
    SUM(oi.quantity) AS total_units_sold,
    COUNT(DISTINCT oi.order_id) AS order_appearances,
    SUM(oi.quantity * oi.unit_price) AS total_revenue_inr
FROM order_items oi
JOIN orders o
    ON oi.order_id = o.order_id
JOIN products p
    ON oi.product_id = p.product_id
WHERE o.order_status NOT IN ('Cancelled', 'Returned')
GROUP BY p.product_id, p.product_name, p.category, p.price
ORDER BY total_units_sold DESC, total_revenue_inr DESC
LIMIT 10;
