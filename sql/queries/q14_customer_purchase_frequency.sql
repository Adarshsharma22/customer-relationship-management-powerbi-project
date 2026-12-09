-- ============================================================================
-- Question 14: Customer purchase frequency
-- Concepts: CTE, Window function (LAG), Date arithmetic, GROUP BY, HAVING, CASE
-- ============================================================================

WITH order_gaps AS (
    SELECT
        customer_id,
        order_id,
        order_date,
        order_date - LAG(order_date) OVER (PARTITION BY customer_id ORDER BY order_date, order_id) AS days_since_prev_order
    FROM orders
    WHERE order_status NOT IN ('Cancelled', 'Returned')
),
customer_freq AS (
    SELECT
        c.customer_id,
        COUNT(og.order_id) AS completed_orders,
        ROUND(AVG(og.days_since_prev_order), 1) AS avg_days_between_orders
    FROM customers c
    LEFT JOIN order_gaps og
        ON c.customer_id = og.customer_id
    GROUP BY c.customer_id
)
SELECT
    CASE
        WHEN completed_orders = 0 THEN '0 Orders'
        WHEN completed_orders = 1 THEN '1 Order'
        WHEN completed_orders BETWEEN 2 AND 3 THEN '2-3 Orders'
        WHEN completed_orders BETWEEN 4 AND 5 THEN '4-5 Orders'
        ELSE '6+ Orders (High Frequency)'
    END AS frequency_bucket,
    COUNT(customer_id) AS customer_count,
    ROUND(100.0 * COUNT(customer_id) / SUM(COUNT(customer_id)) OVER (), 2) AS customer_pct,
    ROUND(AVG(avg_days_between_orders), 1) AS avg_repurchase_interval_days
FROM customer_freq
GROUP BY frequency_bucket
HAVING COUNT(customer_id) > 0
ORDER BY MIN(completed_orders);
