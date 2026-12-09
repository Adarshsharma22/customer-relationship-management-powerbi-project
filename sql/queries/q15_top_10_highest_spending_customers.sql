-- ============================================================================
-- Question 15: Top 10 highest-spending customers
-- Concepts: Multi-table JOIN, CTE, GROUP BY, Window function (DENSE_RANK)
-- ============================================================================

WITH customer_spend AS (
    SELECT
        c.customer_id,
        c.first_name || ' ' || c.last_name AS customer_name,
        c.state,
        c.city,
        c.customer_segment,
        COUNT(DISTINCT o.order_id) AS valid_orders,
        SUM(o.total_amount) AS lifetime_spend_inr,
        ROUND(AVG(o.total_amount), 2) AS avg_order_value_inr,
        MAX(o.order_date) AS last_order_date
    FROM customers c
    JOIN orders o
        ON c.customer_id = o.customer_id
    WHERE o.order_status NOT IN ('Cancelled', 'Returned')
    GROUP BY c.customer_id, c.first_name, c.last_name, c.state, c.city, c.customer_segment
)
SELECT
    DENSE_RANK() OVER (ORDER BY lifetime_spend_inr DESC) AS spend_rank,
    customer_id,
    customer_name,
    city,
    state,
    customer_segment,
    valid_orders,
    lifetime_spend_inr,
    avg_order_value_inr,
    last_order_date
FROM customer_spend
ORDER BY lifetime_spend_inr DESC, valid_orders DESC
LIMIT 10;
