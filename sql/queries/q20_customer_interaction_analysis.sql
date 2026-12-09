-- ============================================================================
-- Question 20: Customer interaction analysis
-- Concepts: CTE, JOIN, GROUP BY, CASE statement, Window functions
-- ============================================================================

WITH customer_value AS (
    SELECT
        customer_id,
        COALESCE(SUM(total_amount) FILTER (WHERE order_status NOT IN ('Cancelled', 'Returned')), 0) AS realized_spend_inr
    FROM orders
    GROUP BY customer_id
)
SELECT
    ci.interaction_type,
    ci.interaction_channel,
    COUNT(ci.interaction_id) AS total_interactions,
    COUNT(DISTINCT ci.customer_id) AS unique_customers_engaged,
    ROUND(100.0 * COUNT(ci.interaction_id) / SUM(COUNT(ci.interaction_id)) OVER (), 2) AS interaction_share_pct,
    ROUND(AVG(COALESCE(cv.realized_spend_inr, 0)), 2) AS avg_customer_spend_inr
FROM customer_interactions ci
LEFT JOIN customer_value cv
    ON ci.customer_id = cv.customer_id
GROUP BY ci.interaction_type, ci.interaction_channel
ORDER BY total_interactions DESC, ci.interaction_type;
