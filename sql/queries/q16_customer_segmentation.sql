-- ============================================================================
-- Question 16: Customer segmentation (Value Tiers & RFM-style classification)
-- Concepts: CTE, LEFT JOIN, Window function (NTILE), CASE, GROUP BY
-- ============================================================================

WITH customer_rfm AS (
    SELECT
        c.customer_id,
        c.customer_segment AS crm_tag,
        COUNT(o.order_id) FILTER (WHERE o.order_status NOT IN ('Cancelled', 'Returned')) AS frequency,
        COALESCE(SUM(o.total_amount) FILTER (WHERE o.order_status NOT IN ('Cancelled', 'Returned')), 0) AS monetary_inr,
        MAX(o.order_date) AS last_purchase_date
    FROM customers c
    LEFT JOIN orders o
        ON c.customer_id = o.customer_id
    GROUP BY c.customer_id, c.customer_segment
),
scored AS (
    SELECT
        *,
        CASE
            WHEN monetary_inr = 0 THEN 'Inactive / Prospect'
            WHEN frequency >= 3 AND monetary_inr >= 50000 THEN 'Champions'
            WHEN frequency >= 2 AND monetary_inr >= 20000 THEN 'Loyal High-Value'
            WHEN frequency >= 2 THEN 'Repeat Mid-Value'
            ELSE 'Single-Purchase Buyers'
        END AS behavioral_tier,
        NTILE(4) OVER (ORDER BY monetary_inr DESC) AS spend_quartile
    FROM customer_rfm
)
SELECT
    behavioral_tier,
    COUNT(customer_id) AS customer_count,
    ROUND(100.0 * COUNT(customer_id) / SUM(COUNT(customer_id)) OVER (), 2) AS customer_share_pct,
    ROUND(AVG(frequency), 2) AS avg_orders,
    ROUND(AVG(monetary_inr), 2) AS avg_spend_inr,
    SUM(monetary_inr) AS tier_total_revenue_inr
FROM scored
GROUP BY behavioral_tier
ORDER BY tier_total_revenue_inr DESC;
