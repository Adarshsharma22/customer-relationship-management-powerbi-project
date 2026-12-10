-- ============================================================================
-- Question 4: Total revenue generated
-- Concepts: Aggregate functions, CASE statements, Subquery
-- ============================================================================

SELECT
    COUNT(order_id) AS total_orders,
    SUM(total_amount) AS gross_order_value_inr,
    SUM(CASE WHEN order_status NOT IN ('Cancelled', 'Returned') THEN total_amount ELSE 0 END) AS net_realized_revenue_inr,
    SUM(CASE WHEN order_status IN ('Cancelled', 'Returned') THEN total_amount ELSE 0 END) AS cancelled_or_returned_inr,
    (
        SELECT COALESCE(SUM(amount), 0)
        FROM payments
        WHERE payment_status = 'Success'
    ) AS confirmed_settled_payments_inr
FROM orders;
