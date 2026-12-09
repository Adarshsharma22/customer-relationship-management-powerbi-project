-- ============================================================================
-- Import Cleaned CSV Datasets into PostgreSQL Production Tables
-- Run from project root:
--   psql -U postgres -d crm_database -f sql/cleaning/02_import_cleaned_csv.sql
-- ============================================================================

TRUNCATE TABLE
    customer_interactions,
    payments,
    order_items,
    orders,
    products,
    customers
RESTART IDENTITY;

\copy customers FROM 'data/cleaned/customers_cleaned.csv' WITH (FORMAT csv, HEADER true, NULL '', ENCODING 'UTF8');
\copy products FROM 'data/cleaned/products_cleaned.csv' WITH (FORMAT csv, HEADER true, NULL '', ENCODING 'UTF8');
\copy orders FROM 'data/cleaned/orders_cleaned.csv' WITH (FORMAT csv, HEADER true, NULL '', ENCODING 'UTF8');
\copy order_items FROM 'data/cleaned/order_items_cleaned.csv' WITH (FORMAT csv, HEADER true, NULL '', ENCODING 'UTF8');
\copy payments FROM 'data/cleaned/payments_cleaned.csv' WITH (FORMAT csv, HEADER true, NULL '', ENCODING 'UTF8');
\copy customer_interactions FROM 'data/cleaned/customer_interactions_cleaned.csv' WITH (FORMAT csv, HEADER true, NULL '', ENCODING 'UTF8');

-- Reset IDENTITY sequences to MAX(id)
SELECT setval(pg_get_serial_sequence('customers', 'customer_id'), COALESCE((SELECT MAX(customer_id) FROM customers), 1));
SELECT setval(pg_get_serial_sequence('products', 'product_id'), COALESCE((SELECT MAX(product_id) FROM products), 1));
SELECT setval(pg_get_serial_sequence('orders', 'order_id'), COALESCE((SELECT MAX(order_id) FROM orders), 1));
SELECT setval(pg_get_serial_sequence('order_items', 'order_item_id'), COALESCE((SELECT MAX(order_item_id) FROM order_items), 1));
SELECT setval(pg_get_serial_sequence('payments', 'payment_id'), COALESCE((SELECT MAX(payment_id) FROM payments), 1));
SELECT setval(pg_get_serial_sequence('customer_interactions', 'interaction_id'), COALESCE((SELECT MAX(interaction_id) FROM customer_interactions), 1));

-- Verify loaded row counts & zero referential integrity violations
SELECT 'customers' AS table_name, COUNT(*) AS row_count FROM customers
UNION ALL SELECT 'products', COUNT(*) FROM products
UNION ALL SELECT 'orders', COUNT(*) FROM orders
UNION ALL SELECT 'order_items', COUNT(*) FROM order_items
UNION ALL SELECT 'payments', COUNT(*) FROM payments
UNION ALL SELECT 'customer_interactions', COUNT(*) FROM customer_interactions;

SELECT 'Orphan orders' AS integrity_check, COUNT(*) AS violation_count
FROM orders o LEFT JOIN customers c ON o.customer_id = c.customer_id
WHERE c.customer_id IS NULL
UNION ALL
SELECT 'Orphan order_items (order)', COUNT(*)
FROM order_items oi LEFT JOIN orders o ON oi.order_id = o.order_id
WHERE o.order_id IS NULL
UNION ALL
SELECT 'Orphan order_items (product)', COUNT(*)
FROM order_items oi LEFT JOIN products p ON oi.product_id = p.product_id
WHERE p.product_id IS NULL
UNION ALL
SELECT 'Orphan payments', COUNT(*)
FROM payments p LEFT JOIN orders o ON p.order_id = o.order_id
WHERE o.order_id IS NULL
UNION ALL
SELECT 'Orphan interactions', COUNT(*)
FROM customer_interactions ci LEFT JOIN customers c ON ci.customer_id = c.customer_id
WHERE c.customer_id IS NULL;
