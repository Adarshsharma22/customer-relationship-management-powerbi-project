# Power BI Desktop CSV Import & Relationship Setup Guide

This guide explains how to import the 6 validated CSV files from `data/powerbi/` directly into **Microsoft Power BI Desktop** without using PostgreSQL as a data source.

---

## 1. Import the 6 CSV Files from `data/powerbi/`

1. Open **Microsoft Power BI Desktop**.
2. Click **Home -> Get data -> Text/CSV**.
3. Import each of the 6 files from `data/powerbi/`:
   - `customers.csv`
   - `products.csv`
   - `orders.csv`
   - `order_items.csv`
   - `payments.csv`
   - `customer_interactions.csv`
4. In each import dialog:
   - **File Origin**: `65001: Unicode (UTF-8)`
   - **Delimiter**: `Comma`
   - **Data Type Detection**: `Based on entire dataset` -> click **Transform Data** (so you can verify every column type in Power Query before loading).

---

## 2. Verify Data Types in Power Query Editor

Check these exact data types before clicking **Close & Apply**:

| Table | Column(s) | Required Power Query Type | Why |
| :--- | :--- | :--- | :--- |
| `customers` | `customer_id`, `age` | Whole Number (`Int64`) | Numeric key & age analytics (`null` supported) |
| `customers` | `pincode` | **Text** | Prevents numeric formatting on 6-digit PINs |
| `customers` | `registration_date` | **Date** | ISO `YYYY-MM-DD` date |
| `products` | `product_id` | Whole Number | Primary Key |
| `products` | `price` | **Fixed decimal number** (Currency) | Exact 2-decimal INR (`₹`) precision |
| `orders` | `order_id`, `customer_id` | Whole Number | Keys |
| `orders` | `order_date` | **Date** | ISO `YYYY-MM-DD` date |
| `orders` | `total_amount` | **Fixed decimal number** | Exact INR total |
| `order_items` | `order_item_id`, `order_id`, `product_id`, `quantity` | Whole Number | Keys & quantities |
| `order_items` | `unit_price` | **Fixed decimal number** | Exact INR price |
| `payments` | `payment_id`, `order_id` | Whole Number | Keys |
| `payments` | `payment_date` | **Date** | ISO `YYYY-MM-DD` date |
| `payments` | `amount` | **Fixed decimal number** | Exact INR amount |
| `customer_interactions` | `interaction_id`, `customer_id` | Whole Number | Keys |
| `customer_interactions` | `interaction_date` | **Date** | ISO `YYYY-MM-DD` date |

Click **Home -> Close & Apply**.

---

## 3. Create `DimDate`, Calculated Columns & Relationships

1. **Create `DimDate`**:
   - Go to **Modeling -> New table** and paste the `DimDate` formula from [powerbi/dax_measures_csv.dax](../powerbi/dax_measures_csv.dax).
   - Select `DimDate` -> **Table tools -> Mark as date table -> `Date`**.
   - Sort `MonthName` by `MonthNumber`, `MonthShort` by `MonthNumber`, and `YearMonth` by `YearMonthSort`.
2. **Add Calculated Columns**:
   - Paste the calculated columns (`Full Name`, `City State`, `Age Group`, `Indian Region`, `Customer Realized Orders`, `Buyer Lifecycle Stage`, `Purchase Frequency Bucket`, `Price Tier`, `Is Realized Order`, `Line Total INR`, `Is Realized Sale`) from [powerbi/dax_measures_csv.dax](../powerbi/dax_measures_csv.dax).
3. **Configure Model Relationships** (Model View — verify Power BI auto-detect didn't create bidirectional or wrong links):

| From Table (Many) | Column | To Table (One) | Column | Cardinality | Cross-Filter | Active |
| :--- | :--- | :--- | :--- | :---: | :---: | :---: |
| `orders` | `customer_id` | `customers` | `customer_id` | `M:1` | Single | **Yes** |
| `orders` | `order_date` | `DimDate` | `Date` | `M:1` | Single | **Yes** |
| `order_items` | `order_id` | `orders` | `order_id` | `M:1` | Single | **Yes** |
| `order_items` | `product_id` | `products` | `product_id` | `M:1` | Single | **Yes** |
| `payments` | `order_id` | `orders` | `order_id` | `M:1` | Single | **Yes** |
| `customer_interactions` | `customer_id` | `customers` | `customer_id` | `M:1` | Single | **Yes** |
| `customers` | `registration_date` | `DimDate` | `Date` | `M:1` | Single | **No** *(used via `USERELATIONSHIP`)* |
| `payments` | `payment_date` | `DimDate` | `Date` | `M:1` | Single | **No** *(optional)* |
| `customer_interactions` | `interaction_date` | `DimDate` | `Date` | `M:1` | Single | **No** *(optional)* |

4. **Set Geography Data Categories** on `customers`:
   - `state` -> **State or Province**
   - `city` -> **City**
   - `pincode` -> **Postal Code**
5. **Create 3 Hierarchies**:
   - `DimDate`: `Year -> Quarter -> MonthName -> Date`
   - `customers`: `Indian Region -> state -> city -> pincode`
   - `products`: `category -> Price Tier -> product_name`
6. **Create `_Measures` Table & Load Theme**:
   - **Home -> Enter data** -> Name: `_Measures` -> create all measures from [powerbi/dax_measures_csv.dax](../powerbi/dax_measures_csv.dax) -> hide `Column1`.
   - **View -> Themes -> Browse for themes** -> [powerbi/crm_theme_light.json](../powerbi/crm_theme_light.json) (or [powerbi/crm_theme_dark.json](../powerbi/crm_theme_dark.json)).

---

## 4. Expected KPI Totals After Import (Quick Verification)

Once loaded, drop temporary cards on a blank page to confirm exact match with PostgreSQL `CRM-DB`:
- `Total Customers`: **5,050**
- `Total Orders`: **10,500** (`Realized Orders`: **9,046**)
- `Total Revenue`: **₹38,52,64,810.00**
- `Average Order Value`: **₹42,589.52**
- `Total Products`: **1,050**
- `Total Successful Payments`: **8,325** (`Total Failed Payments`: **720**)
- `New Customers`: **1,534** | `Repeat Customers`: **2,673** | `Customer Retention Rate`: **63.54%**
