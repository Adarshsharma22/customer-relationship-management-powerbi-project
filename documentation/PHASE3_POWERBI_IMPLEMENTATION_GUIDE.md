# Phase 3: Power BI Implementation Guide (`CRM-DB`)

**Environment:** PostgreSQL `18.6` | Server: `localhost:5432` | Database: `CRM-DB` | Views: `14` | Audit Status: `READY FOR POWER BI`

---

## 1. Inspection of All 14 Existing Analytical Views in `CRM-DB`

All 14 views in `public` fall into two functional groups:

### Group A: Star Schema Views (Import These 7 into Power BI Semantic Model)
Using the 3 Dimension views + 4 Fact views avoids double-counting, prevents many-to-many ambiguity, and enables full cross-filtering across **Date, Geography, Segment, and Product Category**.

| View Name | Role | Rows | Key Columns |
| :--- | :--- | :---: | :--- |
| `vw_dim_date` | Date Dimension | 2,557 | `date_key` (PK, `2020-01-01`..`2026-12-31`), `year`, `quarter`, `month_number`, `month_name`, `year_month`, `year_month_sort`, `indian_financial_year` |
| `vw_dim_customers` | Customer Dimension | 5,050 | `customer_id` (PK), `full_name`, `gender`, `age`, `age_group`, `indian_region`, `state`, `city`, `pincode`, `registration_date`, `customer_segment` |
| `vw_dim_products` | Product Dimension | 1,050 | `product_id` (PK), `product_name`, `category`, `catalog_price_inr`, `price_tier` |
| `vw_fact_orders` | Order Header Fact | 10,500 | `order_id` (PK), `customer_id` (FK), `order_date` (FK), `order_status`, `is_realized_order`, `payment_method`, `total_amount` |
| `vw_fact_order_items` | Sales Line-Item Fact | 21,999 | `order_item_id` (PK), `order_id` (FK), `customer_id`, `product_id` (FK), `order_date`, `is_realized_sale`, `quantity`, `unit_price`, `line_total_inr` |
| `vw_fact_payments` | Payment Fact | 10,774 | `payment_id` (PK), `order_id` (FK), `customer_id`, `payment_date`, `payment_method`, `payment_status`, `amount` |
| `vw_fact_customer_interactions` | Interaction Fact | 5,500 | `interaction_id` (PK), `customer_id` (FK), `interaction_date`, `interaction_type`, `interaction_channel`, `remarks` |

### Group B: Pre-Joined / Aggregated Views (Reference & SQL Verification Only)
Do **not** mix these into the Star Schema model (loading pre-aggregated views alongside fact tables risks circular relationships or double-counting). Use them for direct SQL checks or standalone one-table exploration:

| View Name | Rows | Purpose |
| :--- | :---: | :--- |
| `vw_customer_360` | 5,050 | Customer profile with lifetime orders, revenue, AOV, and interactions |
| `vw_sales_fact` | 21,999 | Denormalized flat order-item + customer + product export |
| `vw_monthly_revenue_summary` | 84 | Pre-aggregated monthly revenue and MoM growth % |
| `vw_state_performance` | 36 | Pre-aggregated state/UT customer, order, and revenue totals |
| `vw_product_category_performance` | 1,050 | Pre-aggregated SKU/category units sold and revenue |
| `vw_payment_reconciliation` | 10,774 | Payments joined with parent order status and order totals |
| `vw_customer_interactions_summary` | 5,500 | Interactions joined with customer state, city, and segment |

---

## 2. View-to-Dashboard Page Mapping

| Dashboard Page | Primary Views Used in Star Schema | Supporting Measures / Columns |
| :--- | :--- | :--- |
| **Page 1: CRM Overview** | `vw_dim_date`, `vw_dim_customers`, `vw_fact_orders`, `vw_fact_order_items` | `[Total Customers]`, `[Total Revenue]`, `[Total Orders]`, `[Average Order Value]`, `[Revenue Growth %]`, `[New Customer Registrations]`, `order_status` |
| **Page 2: Indian Customer Analysis** | `vw_dim_customers`, `vw_fact_order_items`, `vw_fact_orders` | `indian_region`, `state`, `city`, `age_group`, `gender`, `customer_segment`, `[Total Customers]`, `[Total Revenue]` |
| **Page 3: Sales & Revenue** | `vw_dim_date`, `vw_dim_products`, `vw_dim_customers`, `vw_fact_orders`, `vw_fact_order_items`, `vw_fact_payments` | `[Monthly Revenue]`, `[Total Revenue]`, `[Units Sold]`, `[Total Successful Payments]`, `[Total Failed Payments]`, `[Payment Success Rate %]`, `category`, `product_name`, `payment_method` |
| **Page 4: Customer Behaviour & Retention** | `vw_dim_customers`, `vw_dim_date`, `vw_fact_orders`, `vw_fact_order_items`, `vw_fact_customer_interactions` | `[New Customers]`, `[Repeat Customers]`, `[Customer Retention Rate]`, `[Customer Lifetime Value]`, `[Purchase Frequency]`, `Buyer Lifecycle Stage`, `Purchase Frequency Bucket`, `interaction_type`, `interaction_channel` |

---

## 3. Connect Power BI Desktop to PostgreSQL (`CRM-DB`)

1. Open **Microsoft Power BI Desktop**.
2. Click **Home -> Get data -> More... -> Database -> PostgreSQL database -> Connect**.
3. Enter connection details:
   - **Server**: `localhost:5432`
   - **Database**: `CRM-DB`
   - **Data Connectivity mode**: **Import** (recommended for full DAX time-intelligence like `DATESMTD`, `DATEADD`, and `USERELATIONSHIP` with fast visual interactivity).
4. Choose **Database** authentication, enter username `postgres` and your PostgreSQL password, and click **Connect**.
   - *SSL Note:* If a certificate/encryption prompt appears for `localhost`, click **OK** or go to **File -> Options and settings -> Data source settings -> Edit Permissions -> Uncheck "Encrypt connections"**.
   - *Driver Note:* Power BI Desktop `2.138+` bundles the PostgreSQL connector; if an older system prompts for `Npgsql`, install the latest Npgsql MSI (with GAC option) and restart Power BI Desktop.
5. In the **Navigator**, select **only the 7 Star Schema views**:
   - `vw_dim_date`
   - `vw_dim_customers`
   - `vw_dim_products`
   - `vw_fact_orders`
   - `vw_fact_order_items`
   - `vw_fact_payments`
   - `vw_fact_customer_interactions`
6. Click **Transform Data** to confirm column types (`date` for date columns, `Fixed decimal number` or `Decimal number` for INR amounts, `Whole number` for IDs/quantities), then click **Close & Apply**.
   *(Alternatively, paste the queries in [powerbi/postgresql_star_schema.pq](../powerbi/postgresql_star_schema.pq) via **Blank Query -> Advanced Editor**.)*

---

## 4. Data Model, Relationships & Column Configuration

```mermaid
flowchart TB
    DATE["vw_dim_date<br/>(date_key PK)"]
    CUST["vw_dim_customers<br/>(customer_id PK)"]
    PROD["vw_dim_products<br/>(product_id PK)"]
    ORD["vw_fact_orders<br/>(order_id PK)"]
    ITEMS["vw_fact_order_items<br/>(order_item_id PK)"]
    PAY["vw_fact_payments<br/>(payment_id PK)"]
    INT["vw_fact_customer_interactions<br/>(interaction_id PK)"]

    DATE -->|"1:M Active (order_date)"| ORD
    DATE -.->|"1:M Inactive (registration_date)"| CUST
    CUST -->|"1:M Active (customer_id)"| ORD
    CUST -->|"1:M Active (customer_id)"| INT
    ORD -->|"1:M Active (order_id)"| ITEMS
    ORD -->|"1:M Active (order_id)"| PAY
    PROD -->|"1:M Active (product_id)"| ITEMS
```

### Mandatory Model Settings (Do Before Building Visuals)
1. **Mark as Date Table**: Select `vw_dim_date` -> **Table tools -> Mark as date table -> `date_key`**.
2. **Sort-By Columns** (fixes alphabetical month sorting):
   - Select `vw_dim_date[month_name]` -> **Column tools -> Sort by column -> `month_number`**.
   - Select `vw_dim_date[month_short]` -> **Sort by column -> `month_number`**.
   - Select `vw_dim_date[year_month]` -> **Sort by column -> `year_month_sort`**.
3. **Geography Data Categories** (required for India Map on Page 2):
   - `vw_dim_customers[state]` -> **Data category: State or Province**
   - `vw_dim_customers[city]` -> **Data category: City**
   - `vw_dim_customers[pincode]` -> **Data category: Postal Code**
   - `vw_dim_customers[indian_region]` -> **Data category: Continent / Region** (or leave Uncategorized for slicer/bar use)
4. **Hierarchies**:
   - `vw_dim_date`: `Date Hierarchy` (`year` -> `quarter` -> `month_name` -> `date_key`)
   - `vw_dim_customers`: `Geography Hierarchy` (`indian_region` -> `state` -> `city` -> `pincode`)
   - `vw_dim_products`: `Product Hierarchy` (`category` -> `price_tier` -> `product_name`)
5. **Create `_Measures` Table + Calculated Columns**:
   - Click **Home -> Enter data**, name table `_Measures`, click **Load**, create all measures from [powerbi/dax_measures.dax](../powerbi/dax_measures.dax), and hide `Column1`.
   - On `vw_dim_customers`, create the 3 calculated columns (`Customer Realized Orders`, `Buyer Lifecycle Stage`, `Purchase Frequency Bucket`) from the bottom of [powerbi/dax_measures.dax](../powerbi/dax_measures.dax).
6. **Apply Theme**: **View -> Themes -> Browse for themes** -> [powerbi/crm_theme_light.json](../powerbi/crm_theme_light.json) (or [powerbi/crm_theme_dark.json](../powerbi/crm_theme_dark.json)).

---

## 5. Consistent Business Definitions & Expected Verification Totals

Use these verified PostgreSQL `CRM-DB` figures to confirm your DAX measures match SQL `q01`–`q20` after loading:

| Metric / Measure | Consistent Business Definition | Verified `CRM-DB` Value |
| :--- | :--- | :---: |
| **Total Customers** | Unique registered customers (`vw_dim_customers`) | **5,050** |
| **Total Orders** | All orders regardless of status (`vw_fact_orders`) | **10,500** |
| **Realized Orders** | Orders excluding `Cancelled` and `Returned` | **9,046** |
| **Total Revenue** | Sum of `line_total_inr` for realized orders (matches `orders.total_amount`) | **₹38,52,64,810.00** |
| **Total Products** | Distinct SKUs in catalog (`vw_dim_products`) | **1,050** |
| **Average Order Value** | `Total Revenue / Realized Orders` | **₹42,589.52** |
| **Total Successful Payments** | Count of `payments` with `payment_status = "Success"` | **8,325** (`₹35,54,38,653.00`) |
| **Total Failed Payments** | Count of `payments` with `payment_status = "Failed"` | **720** |
| **Active Buying Customers** | Customers with `>= 1` realized order | **4,207** |
| **New Customers** | One-time buyers with exactly `1` realized order | **1,534** |
| **Repeat Customers** | Retained buyers with `>= 2` realized orders | **2,673** |
| **Customer Retention Rate** | `Repeat Customers / Active Buying Customers` | **63.54%** |
| **Average Customer Spending / CLV** | Historical realized spend per active buying customer (`Total Revenue / Active Buying Customers`) | **₹91,577.09** |

---

## 6. Step-by-Step Build Guide for the 4 Dashboard Pages

### Shared Slicer Bar (Add to Top or Left Rail of Every Page & Sync via `View -> Sync slicers`)
1. **Date** (`vw_dim_date[date_key]`, Between style)
2. **State** (`vw_dim_customers[state]`, Dropdown with Search)
3. **City** (`vw_dim_customers[city]`, Dropdown with Search)
4. **Gender** (`vw_dim_customers[gender]`, Dropdown/Tile)
5. **Customer Segment** (`vw_dim_customers[customer_segment]`, Dropdown/Tile)
6. **Product Category** (`vw_dim_products[category]`, Dropdown with Search)

---

### Dashboard Page 1: `CRM Overview`
- **Row 1 — 4 KPI Cards**:
  1. `[Total Customers]`
  2. `[Total Revenue]`
  3. `[Total Orders]` (with subtitle/callout or tooltip showing `[Realized Orders]`)
  4. `[Average Order Value]`
- **Row 2 (Left, 65% width) — Line & Area Chart (`Monthly Revenue Trend`)**:
  - X-axis: `vw_dim_date[year_month]`
  - Y-axis: `[Total Revenue]`
  - Tooltips: `[Realized Orders]`, `[Average Order Value]`, `[Revenue Growth %]`
- **Row 2 (Right, 35% width) — Donut Chart (`Order Status Breakdown`)**:
  - Legend: `vw_fact_orders[order_status]`
  - Values: `[Total Orders]`
  - Detail labels: Category + Data value + % of total
- **Row 3 (Full width) — Clustered Column Chart (`Customer Registration Trends`)**:
  - X-axis: `vw_dim_date[year_month]`
  - Y-axis: `[New Customer Registrations]`

---

### Dashboard Page 2: `Indian Customer Analysis`
- **Left Half (50% width) — Filled Map (`Interactive India Map`)**:
  - Location: `vw_dim_customers[state]` (set Map Settings -> Style: Light/Canvas, Map controls: Auto-zoom ON; enable **Format -> Map settings** in Power BI Options -> Security if Azure/Filled Map prompt appears).
  - Color saturation / Conditional Formatting: `[Total Revenue]` (or `[Total Customers]`)
  - Tooltips: `[Total Customers]`, `[Total Revenue]`, `[Average Customer Spending]`
- **Right Top — Horizontal Bar Chart (`Customers by Indian State`)**:
  - Y-axis: `vw_dim_customers[state]` | X-axis: `[Total Customers]`
- **Right Middle — Horizontal Bar Chart (`Top 10 Customer Cities`)**:
  - Y-axis: `vw_dim_customers[city_state]` | X-axis: `[Total Customers]` | Visual Filter: `city_state` -> **Top N = 10 by `[Total Customers]`**
- **Bottom Row (4 Equal Visuals)**:
  1. Bar Chart (`State-wise Revenue`): Y-axis `state`, X-axis `[Total Revenue]`
  2. Column Chart (`Age Group Distribution`): X-axis `vw_dim_customers[age_group]`, Y-axis `[Total Customers]`
  3. Donut Chart (`Gender Distribution`): Legend `vw_dim_customers[gender]`, Values `[Total Customers]`
  4. Clustered Bar Chart (`Customer Segment Distribution`): Y-axis `vw_dim_customers[customer_segment]`, X-axis `[Total Customers]`

---

### Dashboard Page 3: `Sales & Revenue`
- **Row 1 — 4 KPI Cards**: `[Total Revenue]`, `[Units Sold]`, `[Total Successful Payments]`, `[Total Failed Payments]` (plus `[Payment Success Rate %]`)
- **Row 2 (Left) — Line & Clustered Column Chart (`Monthly & Yearly Revenue`)**:
  - X-axis: `Date Hierarchy` (`year -> quarter -> month_name`)
  - Column Y-axis: `[Total Revenue]` | Line Y-axis: `[Average Order Value]`
- **Row 2 (Right) — Treemap or Horizontal Bar (`Revenue by Product Category`)**:
  - Group/Y-axis: `vw_dim_products[category]` | Values/X-axis: `[Total Revenue]`
- **Row 3 (Left) — Horizontal Bar (`Top 10 Best-Selling Products`)**:
  - Y-axis: `vw_dim_products[product_name]` | X-axis: `[Units Sold]` (Tooltip: `[Total Revenue]`) | Visual Filter: **Top N = 10 by `[Units Sold]`**
- **Row 3 (Middle) — Clustered Bar (`Payment Method & Payment Status`)**:
  - Two clean charts side-by-side or stacked:
    - Chart A (`Payment Method Analysis`): Y-axis `vw_fact_orders[payment_method]`, X-axis `[Total Orders]` & `[Total Revenue]`
    - Chart B (`Successful vs Failed Payments`): Y-axis `vw_fact_payments[payment_status]`, X-axis `Count of payment_id`
- **Row 3 (Right) — Table (`Top 10 Customers by Spending`)**:
  - Columns: `full_name`, `city`, `state`, `customer_segment`, `[Realized Orders]`, `[Total Revenue]`
  - Visual Filter: `full_name` (or `customer_id`) -> **Top N = 10 by `[Total Revenue]`**

---

### Dashboard Page 4: `Customer Behaviour & Retention`
- **Row 1 — 5 KPI Cards**: `[New Customers]`, `[Repeat Customers]`, `[Customer Retention Rate]`, `[Customer Lifetime Value]`, `[Purchase Frequency]`
- **Row 2 (Left) — Donut Chart (`New vs Repeat Customers`)**:
  - Legend: `vw_dim_customers[Buyer Lifecycle Stage]` | Values: `[Total Customers]`
- **Row 2 (Middle) — Clustered Column Chart (`Purchase Frequency Distribution`)**:
  - X-axis: `vw_dim_customers[Purchase Frequency Bucket]` | Y-axis: `[Total Customers]`
- **Row 2 (Right) — Line & Column Chart (`Cohort Retention by Registration Year`)**:
  - X-axis: `Year` (using `vw_dim_customers[registration_date].[Year]`) | Column Y-axis: `[Repeat Customers]` | Line Y-axis: `[Customer Retention Rate]`
- **Row 3 (Left) — Clustered Bar / Matrix (`Customer Segmentation Analysis`)**:
  - Rows/Axis: `vw_dim_customers[customer_segment]` | Values: `[Total Customers]`, `[Total Revenue]`, `[Average Customer Spending]`, `[Customer Retention Rate]`
- **Row 3 (Right) — Stacked Bar Chart (`Customer Interaction Types & Channels`)**:
  - Y-axis: `vw_fact_customer_interactions[interaction_type]` | Legend: `interaction_channel` | X-axis: `[Total Interactions]`

---

### Interactive Drill-Through & Custom Tooltip Pages
1. **Drill-Through Page (`Customer Profile Detail`)** (hide page tab from normal navigation):
   - Drag `vw_dim_customers[customer_id]` and `vw_dim_customers[state]` into **Drill through fields**.
   - Display customer card (`full_name`, `city_state`, `customer_segment`), order history table (`order_id`, `order_date`, `order_status`, `payment_method`, `total_amount`), and interactions table (`interaction_date`, `interaction_type`, `interaction_channel`, `remarks`).
   - Right-click any customer in Page 3's Top 10 Customers table or any State on Page 2 -> **Drill through -> Customer Profile Detail**.
2. **Custom Tooltip Page (`Revenue Tooltip`)** (hide page tab):
   - **Format -> Page information -> Allow use as tooltip = ON**, Canvas size = **Tooltip (`320 x 240`)**.
   - Add compact multi-row card with `[Total Revenue]`, `[Realized Orders]`, `[Average Order Value]`, and `[Revenue Growth %]`.
   - Select charts on Pages 1–3 -> **Format -> General -> Tooltips -> Report page -> `Revenue Tooltip`**.
