-- ============================================================================
-- SQL Data Cleaning Script: Clean raw_staging -> public production tables
-- Run against crm_database after 05_import_raw_csv.sql has loaded raw_staging.
-- This script performs full SQL-based cleaning, deduplication, remapping,
-- validation, and referential integrity enforcement inside PostgreSQL.
-- ============================================================================

BEGIN;

-- Clear production tables in child-to-parent order
TRUNCATE TABLE
    customer_interactions,
    payments,
    order_items,
    orders,
    products,
    customers
RESTART IDENTITY;

-- ----------------------------------------------------------------------------
-- 1. Clean & Deduplicate Customers + Build Canonical ID Mapping
-- ----------------------------------------------------------------------------
CREATE TEMP TABLE tmp_state_defaults (
    state_key      TEXT PRIMARY KEY,
    canonical_state VARCHAR(60) NOT NULL,
    default_city   VARCHAR(80) NOT NULL,
    default_pin    CHAR(6)     NOT NULL
) ON COMMIT DROP;

INSERT INTO tmp_state_defaults (state_key, canonical_state, default_city, default_pin) VALUES
('andhra pradesh', 'Andhra Pradesh', 'Visakhapatnam', '530001'),
('arunachal pradesh', 'Arunachal Pradesh', 'Itanagar', '791111'),
('assam', 'Assam', 'Guwahati', '781001'),
('bihar', 'Bihar', 'Patna', '800001'),
('chhattisgarh', 'Chhattisgarh', 'Raipur', '492001'),
('goa', 'Goa', 'Panaji', '403001'),
('gujarat', 'Gujarat', 'Ahmedabad', '380001'),
('haryana', 'Haryana', 'Gurugram', '122001'),
('himachal pradesh', 'Himachal Pradesh', 'Shimla', '171001'),
('jharkhand', 'Jharkhand', 'Ranchi', '834001'),
('karnataka', 'Karnataka', 'Bengaluru', '560001'),
('kerala', 'Kerala', 'Kochi', '682001'),
('madhya pradesh', 'Madhya Pradesh', 'Indore', '452001'),
('maharashtra', 'Maharashtra', 'Mumbai', '400001'),
('manipur', 'Manipur', 'Imphal', '795001'),
('meghalaya', 'Meghalaya', 'Shillong', '793001'),
('mizoram', 'Mizoram', 'Aizawl', '796001'),
('nagaland', 'Nagaland', 'Kohima', '797001'),
('odisha', 'Odisha', 'Bhubaneswar', '751001'),
('punjab', 'Punjab', 'Ludhiana', '141001'),
('rajasthan', 'Rajasthan', 'Jaipur', '302001'),
('sikkim', 'Sikkim', 'Gangtok', '737101'),
('tamil nadu', 'Tamil Nadu', 'Chennai', '600001'),
('telangana', 'Telangana', 'Hyderabad', '500001'),
('tripura', 'Tripura', 'Agartala', '799001'),
('uttar pradesh', 'Uttar Pradesh', 'Lucknow', '226001'),
('uttarakhand', 'Uttarakhand', 'Dehradun', '248001'),
('west bengal', 'West Bengal', 'Kolkata', '700001'),
('andaman and nicobar islands', 'Andaman and Nicobar Islands', 'Port Blair', '744101'),
('chandigarh', 'Chandigarh', 'Chandigarh', '160001'),
('dadra and nagar haveli and daman and diu', 'Dadra and Nagar Haveli and Daman and Diu', 'Silvassa', '396230'),
('delhi', 'Delhi', 'New Delhi', '110001'),
('jammu and kashmir', 'Jammu and Kashmir', 'Jammu', '180001'),
('ladakh', 'Ladakh', 'Leh', '194101'),
('lakshadweep', 'Lakshadweep', 'Kavaratti', '682555'),
('puducherry', 'Puducherry', 'Puducherry', '605001');

CREATE TEMP TABLE tmp_customer_id_map (
    raw_customer_id       INTEGER PRIMARY KEY,
    canonical_customer_id INTEGER NOT NULL
) ON COMMIT DROP;

WITH normalized_raw AS (
    SELECT
        TRIM(r.customer_id)::INTEGER AS cid,
        INITCAP(REGEXP_REPLACE(TRIM(r.first_name), '\s+', ' ', 'g')) AS first_name,
        INITCAP(REGEXP_REPLACE(TRIM(r.last_name), '\s+', ' ', 'g')) AS last_name,
        CASE LOWER(TRIM(COALESCE(r.gender, '')))
            WHEN 'male' THEN 'Male'
            WHEN 'female' THEN 'Female'
            WHEN 'non-binary' THEN 'Non-Binary'
            ELSE 'Prefer Not to Say'
        END AS gender,
        CASE
            WHEN TRIM(COALESCE(r.age, '')) ~ '^[0-9]+$'
                 AND TRIM(r.age)::INTEGER BETWEEN 18 AND 100
            THEN TRIM(r.age)::SMALLINT
            ELSE NULL
        END AS age,
        -- Repair email whitespace, double dots, and double @@
        CASE
            WHEN NULLIF(TRIM(COALESCE(r.email, '')), '') IS NULL THEN NULL
            WHEN LOWER(REGEXP_REPLACE(REGEXP_REPLACE(REGEXP_REPLACE(TRIM(r.email), '\s+', '', 'g'), '@@+', '@', 'g'), '\.{2,}', '.', 'g'))
                 ~* '^[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}$'
            THEN LOWER(REGEXP_REPLACE(REGEXP_REPLACE(REGEXP_REPLACE(TRIM(r.email), '\s+', '', 'g'), '@@+', '@', 'g'), '\.{2,}', '.', 'g'))
            ELSE NULL
        END AS email,
        -- Standardise +91 mobile numbers
        CASE
            WHEN NULLIF(TRIM(COALESCE(r.phone, '')), '') IS NULL THEN NULL
            WHEN REGEXP_REPLACE(TRIM(r.phone), '[\s\-()]+', '', 'g') ~ '^\+91[6-9][0-9]{9}$'
                THEN REGEXP_REPLACE(TRIM(r.phone), '[\s\-()]+', '', 'g')
            WHEN REGEXP_REPLACE(TRIM(r.phone), '[\s\-()]+', '', 'g') ~ '^[6-9][0-9]{9}$'
                THEN '+91' || REGEXP_REPLACE(TRIM(r.phone), '[\s\-()]+', '', 'g')
            WHEN REGEXP_REPLACE(TRIM(r.phone), '[\s\-()]+', '', 'g') ~ '^0[6-9][0-9]{9}$'
                THEN '+91' || SUBSTRING(REGEXP_REPLACE(TRIM(r.phone), '[\s\-()]+', '', 'g') FROM 2)
            ELSE NULL
        END AS phone,
        sd.canonical_state AS state,
        COALESCE(
            CASE LOWER(REGEXP_REPLACE(TRIM(COALESCE(r.city, '')), '\s+', ' ', 'g'))
                WHEN '' THEN NULL
                WHEN 'vasco da gama' THEN 'Vasco da Gama'
                ELSE INITCAP(REGEXP_REPLACE(TRIM(r.city), '\s+', ' ', 'g'))
            END,
            sd.default_city
        ) AS city,
        CASE
            WHEN TRIM(COALESCE(r.pincode, '')) ~ '^[1-9][0-9]{5}$'
            THEN TRIM(r.pincode)::CHAR(6)
            ELSE sd.default_pin
        END AS pincode,
        TRIM(r.registration_date)::DATE AS registration_date,
        CASE LOWER(TRIM(COALESCE(r.customer_segment, '')))
            WHEN 'new' THEN 'New'
            WHEN 'regular' THEN 'Regular'
            WHEN 'premium' THEN 'Premium'
            WHEN 'vip' THEN 'VIP'
            WHEN 'at-risk' THEN 'At-Risk'
            ELSE 'Regular'
        END AS customer_segment
    FROM raw_staging.customers_raw r
    JOIN tmp_state_defaults sd
      ON LOWER(REGEXP_REPLACE(TRIM(r.state), '\s+', ' ', 'g')) = sd.state_key
),
dedup_by_id AS (
    SELECT *,
           ROW_NUMBER() OVER (
               PARTITION BY cid
               ORDER BY (CASE WHEN email IS NOT NULL THEN 1 ELSE 0 END)
                      + (CASE WHEN phone IS NOT NULL THEN 1 ELSE 0 END)
                      + (CASE WHEN age IS NOT NULL THEN 1 ELSE 0 END) DESC
           ) AS rn_id
    FROM normalized_raw
),
unique_ids AS (
    SELECT * FROM dedup_by_id WHERE rn_id = 1
),
dedup_pass_email AS (
    SELECT *,
           CASE
               WHEN email IS NOT NULL THEN MIN(cid) OVER (PARTITION BY email)
               ELSE cid
           END AS c1
    FROM unique_ids
),
dedup_pass_phone AS (
    SELECT *,
           CASE
               WHEN phone IS NOT NULL THEN LEAST(c1, MIN(c1) OVER (PARTITION BY phone))
               ELSE c1
           END AS c2
    FROM dedup_pass_email
),
dedup_profiles AS (
    SELECT *,
           LEAST(
               c2,
               MIN(c2) OVER (
                   PARTITION BY LOWER(first_name), LOWER(last_name), LOWER(state), registration_date
               )
           ) AS canonical_cid
    FROM dedup_pass_phone
),
inserted_map AS (
    INSERT INTO tmp_customer_id_map (raw_customer_id, canonical_customer_id)
    SELECT cid, canonical_cid FROM dedup_profiles
    RETURNING raw_customer_id, canonical_customer_id
),
canonical_customers AS (
    SELECT DISTINCT ON (canonical_cid)
        canonical_cid AS customer_id,
        first_name,
        last_name,
        gender,
        age,
        email,
        phone,
        state,
        city,
        pincode,
        registration_date,
        customer_segment
    FROM dedup_profiles
    ORDER BY canonical_cid,
             (CASE WHEN email IS NOT NULL THEN 1 ELSE 0 END)
           + (CASE WHEN phone IS NOT NULL THEN 1 ELSE 0 END) DESC,
             cid ASC
),
unique_email_guard AS (
    SELECT
        customer_id,
        first_name,
        last_name,
        gender,
        age,
        CASE
            WHEN email IS NULL THEN NULL
            WHEN ROW_NUMBER() OVER (PARTITION BY email ORDER BY customer_id) = 1 THEN email
            ELSE NULL
        END AS email,
        phone,
        state,
        city,
        pincode,
        registration_date,
        customer_segment
    FROM canonical_customers
)
INSERT INTO customers (
    customer_id, first_name, last_name, gender, age, email, phone,
    state, city, pincode, registration_date, customer_segment
)
SELECT
    customer_id, first_name, last_name, gender, age, email, phone,
    state, city, pincode, registration_date, customer_segment
FROM unique_email_guard;

-- ----------------------------------------------------------------------------
-- 2. Clean Products
-- ----------------------------------------------------------------------------
INSERT INTO products (product_id, product_name, category, price)
SELECT DISTINCT ON (TRIM(product_id)::INTEGER)
    TRIM(product_id)::INTEGER AS product_id,
    REGEXP_REPLACE(TRIM(product_name), '\s+', ' ', 'g') AS product_name,
    CASE LOWER(REGEXP_REPLACE(TRIM(category), '\s+', ' ', 'g'))
        WHEN 'electronics' THEN 'Electronics'
        WHEN 'smartphones & accessories' THEN 'Smartphones & Accessories'
        WHEN 'fashion & ethnic wear' THEN 'Fashion & Ethnic Wear'
        WHEN 'home & kitchen' THEN 'Home & Kitchen'
        WHEN 'groceries & staples' THEN 'Groceries & Staples'
        WHEN 'beauty & personal care' THEN 'Beauty & Personal Care'
        WHEN 'books & stationery' THEN 'Books & Stationery'
        WHEN 'sports & fitness' THEN 'Sports & Fitness'
        WHEN 'home appliances' THEN 'Home Appliances'
        WHEN 'footwear & bags' THEN 'Footwear & Bags'
        ELSE INITCAP(REGEXP_REPLACE(TRIM(category), '\s+', ' ', 'g'))
    END AS category,
    TRIM(price)::NUMERIC(10, 2) AS price
FROM raw_staging.products_raw
WHERE TRIM(price)::NUMERIC(10, 2) > 0
ORDER BY TRIM(product_id)::INTEGER;

-- ----------------------------------------------------------------------------
-- 3. Clean Orders (Remap merged customer IDs & backfill missing payment_method)
-- ----------------------------------------------------------------------------
WITH payment_lookup AS (
    SELECT DISTINCT ON (TRIM(order_id)::INTEGER)
        TRIM(order_id)::INTEGER AS oid,
        CASE LOWER(REGEXP_REPLACE(TRIM(payment_method), '\s+', ' ', 'g'))
            WHEN 'upi' THEN 'UPI'
            WHEN 'credit card' THEN 'Credit Card'
            WHEN 'debit card' THEN 'Debit Card'
            WHEN 'net banking' THEN 'Net Banking'
            WHEN 'cash on delivery' THEN 'Cash on Delivery'
            WHEN 'wallet' THEN 'Wallet'
            ELSE NULL
        END AS pay_method
    FROM raw_staging.payments_raw
    WHERE NULLIF(TRIM(payment_method), '') IS NOT NULL
    ORDER BY TRIM(order_id)::INTEGER, TRIM(payment_id)::INTEGER
)
INSERT INTO orders (order_id, customer_id, order_date, order_status, payment_method, total_amount)
SELECT DISTINCT ON (TRIM(o.order_id)::INTEGER)
    TRIM(o.order_id)::INTEGER AS order_id,
    COALESCE(m.canonical_customer_id, TRIM(o.customer_id)::INTEGER) AS customer_id,
    TRIM(o.order_date)::DATE AS order_date,
    CASE LOWER(TRIM(o.order_status))
        WHEN 'completed' THEN 'Completed'
        WHEN 'shipped' THEN 'Shipped'
        WHEN 'processing' THEN 'Processing'
        WHEN 'pending' THEN 'Pending'
        WHEN 'cancelled' THEN 'Cancelled'
        WHEN 'returned' THEN 'Returned'
        ELSE 'Processing'
    END AS order_status,
    COALESCE(
        CASE LOWER(REGEXP_REPLACE(TRIM(COALESCE(o.payment_method, '')), '\s+', ' ', 'g'))
            WHEN 'upi' THEN 'UPI'
            WHEN 'credit card' THEN 'Credit Card'
            WHEN 'debit card' THEN 'Debit Card'
            WHEN 'net banking' THEN 'Net Banking'
            WHEN 'cash on delivery' THEN 'Cash on Delivery'
            WHEN 'wallet' THEN 'Wallet'
            ELSE NULL
        END,
        pl.pay_method,
        'UPI'
    ) AS payment_method,
    TRIM(o.total_amount)::NUMERIC(12, 2) AS total_amount
FROM raw_staging.orders_raw o
LEFT JOIN tmp_customer_id_map m
  ON TRIM(o.customer_id)::INTEGER = m.raw_customer_id
LEFT JOIN payment_lookup pl
  ON TRIM(o.order_id)::INTEGER = pl.oid
JOIN customers c
  ON c.customer_id = COALESCE(m.canonical_customer_id, TRIM(o.customer_id)::INTEGER)
WHERE TRIM(o.total_amount)::NUMERIC(12, 2) >= 0
ORDER BY TRIM(o.order_id)::INTEGER;

-- ----------------------------------------------------------------------------
-- 4. Clean Order Items (Enforce positive qty/price & valid FK references)
-- ----------------------------------------------------------------------------
INSERT INTO order_items (order_item_id, order_id, product_id, quantity, unit_price)
SELECT DISTINCT ON (TRIM(oi.order_item_id)::INTEGER)
    TRIM(oi.order_item_id)::INTEGER AS order_item_id,
    TRIM(oi.order_id)::INTEGER AS order_id,
    TRIM(oi.product_id)::INTEGER AS product_id,
    TRIM(oi.quantity)::INTEGER AS quantity,
    TRIM(oi.unit_price)::NUMERIC(10, 2) AS unit_price
FROM raw_staging.order_items_raw oi
JOIN orders o ON o.order_id = TRIM(oi.order_id)::INTEGER
JOIN products p ON p.product_id = TRIM(oi.product_id)::INTEGER
WHERE TRIM(oi.quantity)::INTEGER > 0
  AND TRIM(oi.unit_price)::NUMERIC(10, 2) > 0
ORDER BY TRIM(oi.order_item_id)::INTEGER;

-- Reconcile orders.total_amount against SUM(quantity * unit_price)
UPDATE orders o
SET total_amount = sub.computed_total
FROM (
    SELECT order_id, SUM(quantity * unit_price)::NUMERIC(12, 2) AS computed_total
    FROM order_items
    GROUP BY order_id
) sub
WHERE o.order_id = sub.order_id
  AND o.total_amount <> sub.computed_total;

-- ----------------------------------------------------------------------------
-- 5. Clean Payments (Deduplicate identical transactions & validate FKs)
-- ----------------------------------------------------------------------------
WITH cleaned_payments AS (
    SELECT
        TRIM(p.payment_id)::INTEGER AS payment_id,
        TRIM(p.order_id)::INTEGER AS order_id,
        TRIM(p.payment_date)::DATE AS payment_date,
        CASE LOWER(REGEXP_REPLACE(TRIM(p.payment_method), '\s+', ' ', 'g'))
            WHEN 'upi' THEN 'UPI'
            WHEN 'credit card' THEN 'Credit Card'
            WHEN 'debit card' THEN 'Debit Card'
            WHEN 'net banking' THEN 'Net Banking'
            WHEN 'cash on delivery' THEN 'Cash on Delivery'
            WHEN 'wallet' THEN 'Wallet'
            ELSE 'UPI'
        END AS payment_method,
        CASE LOWER(TRIM(p.payment_status))
            WHEN 'success' THEN 'Success'
            WHEN 'pending' THEN 'Pending'
            WHEN 'failed' THEN 'Failed'
            WHEN 'refunded' THEN 'Refunded'
            ELSE 'Pending'
        END AS payment_status,
        TRIM(p.amount)::NUMERIC(12, 2) AS amount
    FROM raw_staging.payments_raw p
    JOIN orders o ON o.order_id = TRIM(p.order_id)::INTEGER
    WHERE TRIM(p.amount)::NUMERIC(12, 2) >= 0
),
dedup_payments AS (
    SELECT *,
           ROW_NUMBER() OVER (
               PARTITION BY order_id, payment_date, payment_method, payment_status, amount
               ORDER BY payment_id
           ) AS rn_tx
    FROM cleaned_payments
)
INSERT INTO payments (payment_id, order_id, payment_date, payment_method, payment_status, amount)
SELECT DISTINCT ON (payment_id)
    payment_id, order_id, payment_date, payment_method, payment_status, amount
FROM dedup_payments
WHERE rn_tx = 1
ORDER BY payment_id;

-- ----------------------------------------------------------------------------
-- 6. Clean Customer Interactions (Remap merged customer IDs & fill remarks)
-- ----------------------------------------------------------------------------
INSERT INTO customer_interactions (
    interaction_id, customer_id, interaction_date,
    interaction_type, interaction_channel, remarks
)
SELECT DISTINCT ON (TRIM(ci.interaction_id)::INTEGER)
    TRIM(ci.interaction_id)::INTEGER AS interaction_id,
    COALESCE(m.canonical_customer_id, TRIM(ci.customer_id)::INTEGER) AS customer_id,
    TRIM(ci.interaction_date)::DATE AS interaction_date,
    CASE LOWER(REGEXP_REPLACE(TRIM(ci.interaction_type), '\s+', ' ', 'g'))
        WHEN 'support ticket' THEN 'Support Ticket'
        WHEN 'product inquiry' THEN 'Product Inquiry'
        WHEN 'complaint' THEN 'Complaint'
        WHEN 'feedback' THEN 'Feedback'
        WHEN 'return request' THEN 'Return Request'
        WHEN 'order follow-up' THEN 'Order Follow-up'
        WHEN 'loyalty inquiry' THEN 'Loyalty Inquiry'
        ELSE 'Support Ticket'
    END AS interaction_type,
    CASE LOWER(REGEXP_REPLACE(TRIM(ci.interaction_channel), '\s+', ' ', 'g'))
        WHEN 'phone' THEN 'Phone'
        WHEN 'email' THEN 'Email'
        WHEN 'whatsapp' THEN 'WhatsApp'
        WHEN 'live chat' THEN 'Live Chat'
        WHEN 'in-app support' THEN 'In-App Support'
        WHEN 'social media' THEN 'Social Media'
        ELSE 'Email'
    END AS interaction_channel,
    COALESCE(NULLIF(REGEXP_REPLACE(TRIM(COALESCE(ci.remarks, '')), '\s+', ' ', 'g'), ''), 'No remarks recorded') AS remarks
FROM raw_staging.customer_interactions_raw ci
LEFT JOIN tmp_customer_id_map m
  ON TRIM(ci.customer_id)::INTEGER = m.raw_customer_id
JOIN customers c
  ON c.customer_id = COALESCE(m.canonical_customer_id, TRIM(ci.customer_id)::INTEGER)
ORDER BY TRIM(ci.interaction_id)::INTEGER;

-- Synchronize IDENTITY sequences after explicit ID inserts
SELECT setval(pg_get_serial_sequence('customers', 'customer_id'), COALESCE((SELECT MAX(customer_id) FROM customers), 1));
SELECT setval(pg_get_serial_sequence('products', 'product_id'), COALESCE((SELECT MAX(product_id) FROM products), 1));
SELECT setval(pg_get_serial_sequence('orders', 'order_id'), COALESCE((SELECT MAX(order_id) FROM orders), 1));
SELECT setval(pg_get_serial_sequence('order_items', 'order_item_id'), COALESCE((SELECT MAX(order_item_id) FROM order_items), 1));
SELECT setval(pg_get_serial_sequence('payments', 'payment_id'), COALESCE((SELECT MAX(payment_id) FROM payments), 1));
SELECT setval(pg_get_serial_sequence('customer_interactions', 'interaction_id'), COALESCE((SELECT MAX(interaction_id) FROM customer_interactions), 1));

COMMIT;
