-- ============================================================================
-- Question 6: Yearly revenue analysis
-- Concepts: Date functions (EXTRACT), CTE, Window function (LAG), Aggregates
-- ============================================================================

WITH yearly_sales AS (
    SELECT
        EXTRACT(YEAR FROM order_date)::INTEGER AS order_year,
        COUNT(DISTINCT order_id) AS total_orders,
        COUNT(DISTINCT customer_id) AS unique_buyers,
        SUM(total_amount) AS total_revenue_inr,
        ROUND(AVG(total_amount), 2) AS avg_order_value_inr
    FROM orders
    WHERE order_status NOT IN ('Cancelled', 'Returned')
    GROUP BY EXTRACT(YEAR FROM order_date)::INTEGER
)
SELECT
    order_year,
    total_orders,
    unique_buyers,
    total_revenue_inr,
    avg_order_value_inr,
    ROUND(
        100.0 * (total_revenue_inr - LAG(total_revenue_inr) OVER (ORDER BY order_year))
        / NULLIF(LAG(total_revenue_inr) OVER (ORDER BY order_year), 0),
        2
    ) AS yoy_revenue_growth_pct
FROM yearly_sales
ORDER BY order_year;
