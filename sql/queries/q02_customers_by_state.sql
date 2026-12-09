-- ============================================================================
-- Question 2: Total customers by Indian state (and Union Territory)
-- Concepts: GROUP BY, Aggregate functions, Window functions (RANK, SUM OVER)
-- ============================================================================

SELECT
    RANK() OVER (ORDER BY COUNT(customer_id) DESC) AS state_rank,
    state,
    COUNT(customer_id) AS total_customers,
    ROUND(100.0 * COUNT(customer_id) / SUM(COUNT(customer_id)) OVER (), 2) AS customer_share_pct,
    ROUND(AVG(age), 1) AS avg_customer_age
FROM customers
GROUP BY state
ORDER BY total_customers DESC, state ASC;
