// ============================================================================
// Power Query M Connection Templates for PostgreSQL (Database: CRM-DB)
// Server: localhost:5432 | PostgreSQL 18.6 | Audit Status: READY FOR POWER BI
//
// Usage in Power BI Desktop:
//   Option A (Recommended): Get Data -> PostgreSQL database ->
//     Server: localhost:5432, Database: CRM-DB -> Select the 7 vw_dim_* & vw_fact_* views.
//   Option B: Get Data -> Blank Query -> Advanced Editor -> Paste each query below.
// ============================================================================

// 1. vw_dim_date
let
    Source = PostgreSQL.Database("localhost:5432", "CRM-DB"),
    public_vw_dim_date = Source{[Schema="public",Item="vw_dim_date"]}[Data]
in
    public_vw_dim_date

// 2. vw_dim_customers
let
    Source = PostgreSQL.Database("localhost:5432", "CRM-DB"),
    public_vw_dim_customers = Source{[Schema="public",Item="vw_dim_customers"]}[Data]
in
    public_vw_dim_customers

// 3. vw_dim_products
let
    Source = PostgreSQL.Database("localhost:5432", "CRM-DB"),
    public_vw_dim_products = Source{[Schema="public",Item="vw_dim_products"]}[Data]
in
    public_vw_dim_products

// 4. vw_fact_orders
let
    Source = PostgreSQL.Database("localhost:5432", "CRM-DB"),
    public_vw_fact_orders = Source{[Schema="public",Item="vw_fact_orders"]}[Data]
in
    public_vw_fact_orders

// 5. vw_fact_order_items
let
    Source = PostgreSQL.Database("localhost:5432", "CRM-DB"),
    public_vw_fact_order_items = Source{[Schema="public",Item="vw_fact_order_items"]}[Data]
in
    public_vw_fact_order_items

// 6. vw_fact_payments
let
    Source = PostgreSQL.Database("localhost:5432", "CRM-DB"),
    public_vw_fact_payments = Source{[Schema="public",Item="vw_fact_payments"]}[Data]
in
    public_vw_fact_payments

// 7. vw_fact_customer_interactions
let
    Source = PostgreSQL.Database("localhost:5432", "CRM-DB"),
    public_vw_fact_customer_interactions = Source{[Schema="public",Item="vw_fact_customer_interactions"]}[Data]
in
    public_vw_fact_customer_interactions
