-- ============================================================================
-- Step 3: Create Performance Indexes on Foreign Keys & Analytical Columns
-- Connect to crm_database before running this script: \c crm_database
-- ============================================================================

-- Customers indexes (geography, segmentation, registration cohort, contact lookup)
CREATE INDEX IF NOT EXISTS idx_customers_state_city
    ON customers (state, city);

CREATE INDEX IF NOT EXISTS idx_customers_segment
    ON customers (customer_segment);

CREATE INDEX IF NOT EXISTS idx_customers_registration_date
    ON customers (registration_date);

CREATE INDEX IF NOT EXISTS idx_customers_pincode
    ON customers (pincode);

-- Products indexes (category filtering & price sorting)
CREATE INDEX IF NOT EXISTS idx_products_category
    ON products (category);

CREATE INDEX IF NOT EXISTS idx_products_price
    ON products (price);

-- Orders indexes (FK join, date-range analytics, status & payment filtering)
CREATE INDEX IF NOT EXISTS idx_orders_customer_id
    ON orders (customer_id);

CREATE INDEX IF NOT EXISTS idx_orders_order_date
    ON orders (order_date);

CREATE INDEX IF NOT EXISTS idx_orders_status
    ON orders (order_status);

CREATE INDEX IF NOT EXISTS idx_orders_customer_date
    ON orders (customer_id, order_date DESC);

-- Order items indexes (FK joins for order breakdown and product sales)
CREATE INDEX IF NOT EXISTS idx_order_items_order_id
    ON order_items (order_id);

CREATE INDEX IF NOT EXISTS idx_order_items_product_id
    ON order_items (product_id);

-- Payments indexes (FK join, payment status & date reconciliation)
CREATE INDEX IF NOT EXISTS idx_payments_order_id
    ON payments (order_id);

CREATE INDEX IF NOT EXISTS idx_payments_status_date
    ON payments (payment_status, payment_date);

CREATE INDEX IF NOT EXISTS idx_payments_method
    ON payments (payment_method);

-- Customer interactions indexes (FK join, channel/type & date analysis)
CREATE INDEX IF NOT EXISTS idx_interactions_customer_id
    ON customer_interactions (customer_id);

CREATE INDEX IF NOT EXISTS idx_interactions_date_type
    ON customer_interactions (interaction_date, interaction_type);

CREATE INDEX IF NOT EXISTS idx_interactions_channel
    ON customer_interactions (interaction_channel);
