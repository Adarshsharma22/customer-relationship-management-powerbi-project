-- ============================================================================
-- Question 11: Successful versus failed payments
-- Concepts: GROUP BY, CASE statement, CTE, Subquery, Window function
-- ============================================================================

WITH retry_orders AS (
    SELECT
        order_id
    FROM payments
    GROUP BY order_id
    HAVING COUNT(*) FILTER (WHERE payment_status = 'Failed') > 0
       AND COUNT(*) FILTER (WHERE payment_status = 'Success') > 0
)
SELECT
    payment_status,
    CASE
        WHEN payment_status = 'Success' THEN 'Settled'
        WHEN payment_status = 'Failed' THEN 'Declined / Error'
        WHEN payment_status = 'Refunded' THEN 'Reversed to Customer'
        ELSE 'Awaiting Confirmation'
    END AS status_category,
    COUNT(payment_id) AS transaction_count,
    ROUND(100.0 * COUNT(payment_id) / SUM(COUNT(payment_id)) OVER (), 2) AS transaction_share_pct,
    SUM(amount) AS total_amount_inr,
    ROUND(AVG(amount), 2) AS avg_transaction_amount_inr,
    (SELECT COUNT(*) FROM retry_orders) AS orders_recovered_after_retry
FROM payments
GROUP BY payment_status
ORDER BY transaction_count DESC;
