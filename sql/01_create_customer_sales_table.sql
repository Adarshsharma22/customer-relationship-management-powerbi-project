-- ============================================================================
-- Single-Table CRM Schema for PostgreSQL (Database: CRM-DB)
-- Creates ONLY ONE table: public.customer_sales
-- ============================================================================

DROP TABLE IF EXISTS customer_sales;

CREATE TABLE customer_sales (
    transaction_id  INTEGER        PRIMARY KEY,
    customer_id     INTEGER        NOT NULL,
    customer_name   VARCHAR(120)   NOT NULL,
    state           VARCHAR(60)    NOT NULL,
    region          VARCHAR(20)    NOT NULL CHECK (region IN ('North', 'South', 'East', 'West', 'Central')),
    date            DATE           NOT NULL,
    product         VARCHAR(150)   NOT NULL,
    revenue         NUMERIC(12, 2) NOT NULL CHECK (revenue > 0),
    cost            NUMERIC(12, 2) NOT NULL CHECK (cost > 0),
    profit          NUMERIC(12, 2) NOT NULL CHECK (profit = revenue - cost),
    year            SMALLINT       NOT NULL CHECK (year = EXTRACT(YEAR FROM date)::SMALLINT),
    quarter         CHAR(2)        NOT NULL CHECK (quarter IN ('Q1', 'Q2', 'Q3', 'Q4')),
    month           VARCHAR(15)    NOT NULL CHECK (
                        month IN (
                            'January', 'February', 'March', 'April', 'May', 'June',
                            'July', 'August', 'September', 'October', 'November', 'December'
                        )
                    ),
    type_of_sale    VARCHAR(20)    NOT NULL CHECK (type_of_sale IN ('Domestic', 'Export'))
);

COMMENT ON TABLE customer_sales IS
    'Single flat CRM sales table covering all 36 Indian States/UTs (20 customers each = 720 unique customers) with Domestic and Export INR-equivalent transactions.';

-- Performance indexes for analytical filtering and Power BI / SQL queries
CREATE INDEX idx_customer_sales_date
    ON customer_sales (date);

CREATE INDEX idx_customer_sales_state
    ON customer_sales (state);

CREATE INDEX idx_customer_sales_region
    ON customer_sales (region);

CREATE INDEX idx_customer_sales_customer_id
    ON customer_sales (customer_id);

CREATE INDEX idx_customer_sales_type_of_sale
    ON customer_sales (type_of_sale);
