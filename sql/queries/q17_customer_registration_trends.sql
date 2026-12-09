-- ============================================================================
-- Question 17: Customer registration trends
-- Concepts: Date functions (DATE_TRUNC, TO_CHAR), CTE, Window functions (SUM OVER, LAG)
-- ============================================================================

WITH monthly_registrations AS (
    SELECT
        DATE_TRUNC('month', registration_date)::DATE AS reg_month,
        COUNT(customer_id) AS new_customers
    FROM customers
    GROUP BY DATE_TRUNC('month', registration_date)::DATE
)
SELECT
    TO_CHAR(reg_month, 'YYYY-MM') AS registration_month,
    new_customers,
    LAG(new_customers) OVER (ORDER BY reg_month) AS prev_month_registrations,
    SUM(new_customers) OVER (ORDER BY reg_month) AS cumulative_customers
FROM monthly_registrations
ORDER BY reg_month;
