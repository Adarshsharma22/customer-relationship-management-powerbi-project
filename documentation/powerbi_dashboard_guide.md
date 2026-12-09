# Power BI Dashboard Build, Connection & Refresh Guide

This guide provides step-by-step instructions to connect Microsoft Power BI Desktop (`2.138+`) directly to PostgreSQL `crm_database`, build the 4 interactive CRM dashboards using the Star Schema views and DAX library, refresh live data, and export `.pbix` + screenshots.

---

## 1. Prerequisites (Ensure PostgreSQL Is Loaded)

If you have not yet loaded `crm_database`, run these commands in PowerShell from the project root:

```powershell
$psql = "C:\Program Files\PostgreSQL\18\bin\psql.exe"

# Step 1 & 2: Create database, schema, indexes, and load cleaned CSVs
& $psql -U postgres -f sql/schema/01_create_database.sql
& $psql -U postgres -d crm_database -f sql/schema/02_create_tables.sql
& $psql -U postgres -d crm_database -f sql/schema/03_create_indexes.sql
& $psql -U postgres -d crm_database -f sql/cleaning/02_import_cleaned_csv.sql

# Step 2 & 3: Create Analytical & Star Schema Views
& $psql -U postgres -d crm_database -f sql/views/01_powerbi_analytical_views.sql
& $psql -U postgres -d crm_database -f sql/views/02_powerbi_star_schema_views.sql
```

> **Note:** If Power BI Desktop prompts for SSL or Npgsql when connecting to local PostgreSQL, ensure `Npgsql` is installed or in Power BI **Data source settings -> Edit Permissions -> Uncheck "Encrypt connections"** for `localhost`.

---

## 2. Connect PostgreSQL `crm_database` to Power BI Desktop

1. Open **Microsoft Power BI Desktop**.
2. Click **Get data -> More... -> Database -> PostgreSQL database -> Connect**.
3. Enter:
   - **Server**: `localhost:5432`
   - **Database**: `crm_database`
   - **Data Connectivity mode**: **Import** (recommended for full DAX time-intelligence & fast cross-filtering; **DirectQuery** also works with all views).
4. Enter your PostgreSQL username (`postgres`) and password.
5. In the **Navigator**, select the 7 Star Schema views:
   - `vw_dim_date`
   - `vw_dim_customers`
   - `vw_dim_products`
   - `vw_fact_orders`
   - `vw_fact_order_items`
   - `vw_fact_payments`
   - `vw_fact_customer_interactions`
6. Click **Load** (or **Transform Data** to verify column data types, then **Close & Apply**).
   *(Alternatively, paste the M scripts from [powerbi/postgresql_star_schema.pq](../powerbi/postgresql_star_schema.pq) into **Blank Query -> Advanced Editor**.)*

---

## 3. Configure Relationships, Hierarchies & DAX

1. Go to **Model view**:
   - Configure the relationships listed in [documentation/dax_measures_guide.md](dax_measures_guide.md).
   - Mark `vw_dim_date` as Date Table (`date_key`).
   - Create the 3 hierarchies:
     - **Date Hierarchy**: `year -> quarter -> month_name -> date_key`
     - **Geography Hierarchy**: `indian_region -> state -> city -> pincode`
     - **Product Hierarchy**: `category -> price_tier -> product_name`
2. Click **Enter data**, create an empty table named `_Measures`, and create each measure from [powerbi/dax_measures.dax](../powerbi/dax_measures.dax). Hide the dummy `Column1` in `_Measures`.
3. Apply the custom CRM theme:
   - **View -> Themes (dropdown) -> Browse for themes** -> select [powerbi/crm_theme_light.json](../powerbi/crm_theme_light.json) (or [powerbi/crm_theme_dark.json](../powerbi/crm_theme_dark.json)).

---

## 4. Build the 4 Dashboard Pages + Drill-Through & Tooltips

### Shared Slicer Bar (Top or Left Panel — Sync across pages via `View -> Sync slicers`)
- **Date Slicer** (`vw_dim_date[date_key]` — Between)
- **State Slicer** (`vw_dim_customers[state]`)
- **City Slicer** (`vw_dim_customers[city]`)
- **Gender Slicer** (`vw_dim_customers[gender]`)
- **Customer Segment Slicer** (`vw_dim_customers[customer_segment]`)
- **Product Category Slicer** (`vw_dim_products[category]`)

### Page 1: `CRM Overview`
- **Top KPI Row (4 Cards)**: `Total Customers`, `Total Revenue`, `Total Orders`, `Average Order Value`.
- **Line & Area Chart**: Monthly Revenue Trend (`vw_dim_date[year_month]` vs `[Total Revenue]` and `[Revenue Growth %]` tooltip).
- **Donut / Bar Chart**: Order Status Breakdown (`vw_fact_orders[order_status]` vs `[Total Orders]`).
- **Column Chart**: Customer Registration Trends (`vw_dim_date[year_month]` vs `[New Customer Registrations]`).

### Page 2: `Indian Customer Analysis`
- **Filled Map / Bubble Map**: Interactive India Map (`vw_dim_customers[state]` as Location, `[Total Customers]` & `[Total Revenue]` as Bubble Size/Color Saturation — set Data Category of `state` to *State or Province* and `city` to *City*).
- **Horizontal Bar Chart**: Customer Distribution Across Indian States (`state` vs `[Total Customers]`).
- **Horizontal Bar Chart (Top N = 10)**: Top 10 Customer Cities (`city` vs `[Total Customers]`).
- **Bar/Treemap**: State-wise Revenue (`state` vs `[Total Revenue]`).
- **Stacked Column / Donut Charts**: Age Group Distribution (`age_group`), Gender Distribution (`gender`), Customer Segment Distribution (`customer_segment`).

### Page 3: `Sales & Revenue Analysis`
- **Combo / Clustered Column Chart**: Monthly & Yearly Revenue (`Date Hierarchy` vs `[Total Revenue]` and `[Average Order Value]`).
- **Top 10 Horizontal Bar**: Top-Selling Products (`product_name` Top 10 by `[Units Sold]` / `[Total Revenue]`).
- **Treemap / Bar Chart**: Revenue by Product Category (`category` vs `[Total Revenue]`).
- **Bar / Pie Chart**: Payment Method Analysis (`vw_fact_orders[payment_method]` vs `[Total Orders]`, `[Total Revenue]`).
- **Clustered Bar / KPI**: Successful vs Failed Payments (`vw_fact_payments[payment_status]` vs `COUNTROWS` + `[Total Successful Payments]`, `[Total Failed Payments]`, `[Payment Success Rate %]`).
- **Table / Bar Chart (Top N = 10)**: Top 10 Customers by Spending (`full_name`, `state`, `customer_segment`, `[Realized Orders]`, `[Total Revenue]`).

### Page 4: `Customer Behaviour & Retention`
- **Top KPI Row**: `New Customers`, `Repeat Customers`, `Customer Retention Rate`, `Customer Lifetime Value`, `Purchase Frequency`.
- **Donut / Stacked Bar**: New vs Repeat Customers (`buyer_lifecycle_stage` from `vw_customer_360` or `New Customers` vs `Repeat Customers`).
- **Line / Column Chart**: Cohort Customer Retention & Registration Cohort (`vw_dim_customers[registration_month]` vs `[Customer Retention Rate]`).
- **Bar Chart**: Purchase Frequency Distribution (`vw_customer_360[valid_orders]` bucketed vs `[Total Customers]`).
- **Scatter / Matrix**: Customer Segmentation Analysis (`customer_segment` vs `[Total Customers]`, `[Total Revenue]`, `[Average Customer Spending]`).
- **Stacked Bar Chart**: Customer Interaction Types & Channels (`interaction_type`, `interaction_channel` vs `[Total Interactions]`).

### Interactive Drill-Through & Tooltip Pages
- **Drill-Through Page (`Customer Detail`)**: Add `vw_dim_customers[customer_id]` and `vw_dim_customers[state]` to **Drill through** fields; show customer order history table (`order_id`, `order_date`, `order_status`, `total_amount`) and interaction log (`interaction_date`, `interaction_type`, `remarks`).
- **Custom Tooltip Page (`Tooltip_Revenue_Detail`)**: Enable **Page information -> Allow use as tooltip** (`320 x 240 px`), showing `[Total Revenue]`, `[Realized Orders]`, `[Average Order Value]`, and `[Revenue Growth %]`. Assign to charts under **Format -> General -> Tooltips**.

---

## 5. Save, Refresh & Export Deliverables

1. **Refresh Data**: Click **Home -> Refresh** anytime PostgreSQL tables are updated.
2. **Save `.pbix`**: Click **File -> Save As** and save as `powerbi/crm_dashboard.pbix`.
3. **Save Screenshots**: Capture screenshots of all 4 dashboard pages and store them in `documentation/screenshots/` (`dashboard_1_overview.png` .. `dashboard_4_retention.png`).
