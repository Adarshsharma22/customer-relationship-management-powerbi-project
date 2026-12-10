# Power BI Data Dictionary (`data/powerbi/customer_sales.csv`)

**Source File:** `data/powerbi/customer_sales.csv` (UTF-8, CSV, 1,800 rows)  
**Model Structure:** Single flat table (`customer_sales`) — **No PostgreSQL connection**.  
**Currency Convention:** All monetary columns (`revenue`, `cost`, `profit`) represent **Indian Rupees (INR, ₹)** formatted to 2 decimal places (`₹#,##0.00`). For **Export** transactions, values reflect **INR-equivalent** amounts.

---

## 1. Source CSV Columns (14 Columns)

| # | Column Name | Power Query Type | Power BI Modeling Category / Format | Nullable | Description & Business Rules |
| :---: | :--- | :--- | :--- | :---: | :--- |
| 1 | `transaction_id` | Whole Number (`Int64`) | Uncategorized (`#,##0`, Summarize: Don't Summarize) | No | Unique transaction primary key (`1`–`1800`). |
| 2 | `customer_id` | Whole Number (`Int64`) | Uncategorized (`#,##0`, Summarize: Don't Summarize) | No | Unique customer identifier (`1`–`720`; 20 per State/UT). |
| 3 | `customer_name` | Text | Uncategorized | No | Fictional Indian customer full name (`First Last`). |
| 4 | `state` | Text | **Data category: `State or Province`** | No | Official name of Indian State (28) or Union Territory (8). |
| 5 | `region` | Text | Uncategorized | No | Indian region (`North`, `South`, `East`, `West`, `Central`). |
| 6 | `date` | **Date** | ISO `YYYY-MM-DD` (Format: `dd-MMM-yyyy` in visuals) | No | Sales transaction date (`2023-01-01` to `2026-12-08`). |
| 7 | `product` | Text | Uncategorized | No | Product name across 8 categories (40 unique SKUs). |
| 8 | `revenue` | **Fixed decimal number** | Currency (`₹#,##0.00`) | No | Positive selling amount in INR (`> 0`). |
| 9 | `cost` | **Fixed decimal number** | Currency (`₹#,##0.00`) | No | Positive product/transaction cost in INR (`> 0`). |
| 10 | `profit` | **Fixed decimal number** | Currency (`₹#,##0.00`) | No | Net profit (`revenue - cost`). Negative in `86` controlled loss cases. |
| 11 | `year` | Whole Number (`Int64`) | Uncategorized (Summarize: Don't Summarize) | No | Calendar year extracted from `date` (`2023`–`2026`). |
| 12 | `quarter` | Text | Uncategorized | No | Calendar quarter (`Q1`, `Q2`, `Q3`, `Q4`) derived from `date`. |
| 13 | `month` | Text | **Sort by column: `Month Number`** | No | Full month name (`January`–`December`) derived from `date`. |
| 14 | `type_of_sale` | Text | Uncategorized | No | Sale channel: `Domestic` (`1,482` rows) or `Export` (`318` rows). |

---

## 2. Helper Calculated Columns (Added in Power BI on `customer_sales`)

| Column Name | DAX Formula | Purpose |
| :--- | :--- | :--- |
| `Month Number` | `MONTH ( customer_sales[date] )` | Sorts `month` chronologically (`January` -> `December`). |
| `Year-Month` | `FORMAT ( customer_sales[date], "YYYY-MM" )` | Clean monthly X-axis label (`2023-01` .. `2026-12`). |
| `Year-Month Sort` | `customer_sales[year] * 100 + customer_sales[Month Number]` | Sorts `Year-Month` chronologically and drives `[Monthly Revenue]`. |

---

## 3. DAX Measures Summary (`powerbi/powerbi_dax_measures.dax`)

| Measure | Format | Formula |
| :--- | :--- | :--- |
| `Total Revenue` | `₹#,##0.00` | `SUM ( customer_sales[revenue] )` |
| `Total Cost` | `₹#,##0.00` | `SUM ( customer_sales[cost] )` |
| `Total Profit` | `₹#,##0.00` | `SUM ( customer_sales[profit] )` |
| `Profit Margin %` | `0.00%` | `DIVIDE ( [Total Profit], [Total Revenue], 0 )` |
| `Total Transactions` | `#,##0` | `DISTINCTCOUNT ( customer_sales[transaction_id] )` |
| `Total Customers` | `#,##0` | `DISTINCTCOUNT ( customer_sales[customer_id] )` |
| `Average Revenue per Transaction` | `₹#,##0.00` | `DIVIDE ( [Total Revenue], [Total Transactions], 0 )` |
| `Average Profit per Transaction` | `₹#,##0.00` | `DIVIDE ( [Total Profit], [Total Transactions], 0 )` |
| `Domestic Revenue` | `₹#,##0.00` | `CALCULATE ( [Total Revenue], customer_sales[type_of_sale] = "Domestic" )` |
| `Export Revenue` | `₹#,##0.00` | `CALCULATE ( [Total Revenue], customer_sales[type_of_sale] = "Export" )` |
| `Domestic Sales %` | `0.00%` | `DIVIDE ( [Domestic Revenue], [Total Revenue], 0 )` |
| `Export Sales %` | `0.00%` | `DIVIDE ( [Export Revenue], [Total Revenue], 0 )` |
| `Year-over-Year Revenue Growth %` | `+0.00%;-0.00%;0.00%` | Compares `[Total Revenue]` for `MAX(year)` vs `year - 1` using `REMOVEFILTERS` on date columns. |
| `Monthly Revenue` | `₹#,##0.00` | Evaluates `[Total Revenue]` for `MAX ( customer_sales[Year-Month Sort] )`. |
