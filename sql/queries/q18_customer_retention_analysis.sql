-- ============================================================================
-- Question 18: Customer retention analysis (Registration Cohort & Repeat Purchase)
-- Concepts: CTE, Date functions (EXTRACT, AGE), LEFT JOIN, CASE, GROUP BY
-- ============================================================================

WITH cohort_orders AS (
    SELECT
        c.customer_id,
        EXTRACT(YEAR FROM c.registration_date)::INTEGER AS cohort_year,
        COUNT(o.order_id) FILTER (WHERE o.order_status NOT IN ('Cancelled', 'Returned')) AS valid_orders,
        MAX(o.order_date) FILTER (WHERE o.order_status NOT IN ('Cancelled', 'Returned')) AS last_order_date,
        MIN(o.order_date) FILTER (WHERE o.order_status NOT IN ('Cancelled', 'Returned')) AS first_order_date
    FROM customers c
    LEFT JOIN orders o
        ON c.customer_id = o.customer_id
    GROUP BY c.customer_id, EXTRACT(YEAR FROM c.registration_date)::INTEGER
)
SELECT
    cohort_year,
    COUNT(customer_id) AS cohort_size,
    COUNT(*) FILTER (WHERE valid_orders >= 1) AS converted_buyers,
    COUNT(*) FILTER (WHERE valid_orders >= 2) AS retained_repeat_buyers,
    ROUND(100.0 * COUNT(*) FILTER (WHERE valid_orders >= 1) / NULLIF(COUNT(customer_id), 0), 2) AS conversion_rate_pct,
    ROUND(100.0 * COUNT(*) FILTER (WHERE valid_orders >= 2) / NULLIF(COUNT(*) FILTER (WHERE valid_orders >= 1), 0), 2) AS repeat_retention_rate_pct,
    ROUND(AVG(CASE WHEN valid_orders >= 2 THEN (last_order_date - first_order_date) END), 1) AS avg_retained_lifespan_days
FROM cohort_orders
GROUP BY cohort_year
ORDER BY cohort_year;
