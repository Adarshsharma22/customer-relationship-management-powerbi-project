-- ============================================================================
-- Question 5: Monthly revenue analysis
-- Concepts: Date functions (DATE_TRUNC, TO_CHAR), CTE, Window functions (LAG, SUM OVER)
-- ============================================================================

WITH monthly_sales AS (
    SELECT
        DATE_TRUNC('month', order_date)::DATE AS month_start,
        COUNT(DISTINCT order_id) AS total_orders,
        COUNT(DISTINCT customer_id) AS active_customers,
        SUM(total_amount) AS monthly_revenue_inr
    FROM orders
    WHERE order_status NOT IN ('Cancelled', 'Returned')
    GROUP BY DATE_TRUNC('month', order_date)::DATE
)
SELECT
    TO_CHAR(month_start, 'YYYY-MM') AS year_month,
    total_orders,
    active_customers,
    monthly_revenue_inr,
    LAG(monthly_revenue_inr) OVER (ORDER BY month_start) AS prev_month_revenue_inr,
    ROUND(
        100.0 * (monthly_revenue_inr - LAG(monthly_revenue_inr) OVER (ORDER BY month_start))
        / NULLIF(LAG(monthly_revenue_inr) OVER (ORDER BY month_start), 0),
        2
    ) AS mom_growth_pct,
    SUM(monthly_revenue_inr) OVER (ORDER BY month_start) AS cumulative_revenue_inr
FROM monthly_sales
ORDER BY month_start;
