-- ============================================================================
-- Question 10: Payment method distribution
-- Concepts: CTE, JOIN, GROUP BY, Window function (SUM OVER)
-- ============================================================================

WITH order_payment_summary AS (
    SELECT
        payment_method,
        COUNT(order_id) AS order_count,
        SUM(total_amount) AS order_value_inr
    FROM orders
    GROUP BY payment_method
),
payment_tx_summary AS (
    SELECT
        payment_method,
        COUNT(payment_id) AS payment_attempts,
        COUNT(*) FILTER (WHERE payment_status = 'Success') AS successful_attempts,
        SUM(CASE WHEN payment_status = 'Success' THEN amount ELSE 0 END) AS settled_amount_inr
    FROM payments
    GROUP BY payment_method
)
SELECT
    o.payment_method,
    o.order_count,
    ROUND(100.0 * o.order_count / SUM(o.order_count) OVER (), 2) AS order_share_pct,
    o.order_value_inr,
    p.payment_attempts,
    p.successful_attempts,
    ROUND(100.0 * p.successful_attempts / NULLIF(p.payment_attempts, 0), 2) AS success_rate_pct,
    p.settled_amount_inr
FROM order_payment_summary o
LEFT JOIN payment_tx_summary p
    ON o.payment_method = p.payment_method
ORDER BY o.order_count DESC;
