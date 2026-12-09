// ============================================================================
// Power Query M Connection Templates for PostgreSQL (crm_database)
// Usage in Power BI Desktop:
//   Get Data -> Blank Query -> Advanced Editor -> Paste query per table.
// Replace "localhost:5432" if your PostgreSQL host/port differs.
// ============================================================================

// 1. vw_dim_date
let
    Source = PostgreSQL.Database("localhost:5432", "crm_database"),
    public_vw_dim_date = Source{[Schema="public",Item="vw_dim_date"]}[Data]
in
    public_vw_dim_date

// 2. vw_dim_customers
let
    Source = PostgreSQL.Database("localhost:5432", "crm_database"),
    public_vw_dim_customers = Source{[Schema="public",Item="vw_dim_customers"]}[Data]
in
    public_vw_dim_customers

// 3. vw_dim_products
let
    Source = PostgreSQL.Database("localhost:5432", "crm_database"),
    public_vw_dim_products = Source{[Schema="public",Item="vw_dim_products"]}[Data]
in
    public_vw_dim_products

// 4. vw_fact_orders
let
    Source = PostgreSQL.Database("localhost:5432", "crm_database"),
    public_vw_fact_orders = Source{[Schema="public",Item="vw_fact_orders"]}[Data]
in
    public_vw_fact_orders

// 5. vw_fact_order_items
let
    Source = PostgreSQL.Database("localhost:5432", "crm_database"),
    public_vw_fact_order_items = Source{[Schema="public",Item="vw_fact_order_items"]}[Data]
in
    public_vw_fact_order_items

// 6. vw_fact_payments
let
    Source = PostgreSQL.Database("localhost:5432", "crm_database"),
    public_vw_fact_payments = Source{[Schema="public",Item="vw_fact_payments"]}[Data]
in
    public_vw_fact_payments

// 7. vw_fact_customer_interactions
let
    Source = PostgreSQL.Database("localhost:5432", "crm_database"),
    public_vw_fact_customer_interactions = Source{[Schema="public",Item="vw_fact_customer_interactions"]}[Data]
in
    public_vw_fact_customer_interactions
