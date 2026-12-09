# DAX Measures & Data Model Documentation

This document details the Power BI Star Schema relationships, hierarchies, and every DAX measure defined in [powerbi/dax_measures.dax](../powerbi/dax_measures.dax).

---

## 1. Star Schema Relationships

| From Table (Many) | Column | To Table (One) | Column | Cardinality | Cross-Filter | Active |
| :--- | :--- | :--- | :--- | :---: | :---: | :---: |
| `vw_fact_orders` | `customer_id` | `vw_dim_customers` | `customer_id` | `M:1` | Single | Yes |
| `vw_fact_orders` | `order_date` | `vw_dim_date` | `date_key` | `M:1` | Single | Yes |
| `vw_fact_order_items` | `order_id` | `vw_fact_orders` | `order_id` | `M:1` | Single | Yes |
| `vw_fact_order_items` | `product_id` | `vw_dim_products` | `product_id` | `M:1` | Single | Yes |
| `vw_fact_order_items` | `customer_id` | `vw_dim_customers` | `customer_id` | `M:1` | Single | No *(via `vw_fact_orders`)* |
| `vw_fact_payments` | `order_id` | `vw_fact_orders` | `order_id` | `M:1` | Single | Yes |
| `vw_fact_payments` | `payment_date` | `vw_dim_date` | `date_key` | `M:1` | Single | No *(use `USERELATIONSHIP` if sliced by payment date)* |
| `vw_fact_customer_interactions` | `customer_id` | `vw_dim_customers` | `customer_id` | `M:1` | Single | Yes |
| `vw_dim_customers` | `registration_date` | `vw_dim_date` | `date_key` | `M:1` | Single | No *(activated in `New Customer Registrations`)* |

> **Required Table Configuration in Power BI:** Mark `vw_dim_date` as the **Date Table** (`Table tools -> Mark as date table -> date_key`). Sort `month_name` by `month_number` and `year_month` by `year_month_sort`.

---

## 2. Model Hierarchies

1. **Date Hierarchy** (`vw_dim_date`): `year` -> `quarter` -> `month_name` -> `date_key`
2. **Geography Hierarchy** (`vw_dim_customers`): `indian_region` -> `state` -> `city` -> `pincode`
3. **Product Hierarchy** (`vw_dim_products`): `category` -> `price_tier` -> `product_name`

---

## 3. DAX Measures Reference

| Measure Name | Format | Formula Summary | Business Purpose |
| :--- | :--- | :--- | :--- |
| **Total Customers** | `#,##0` | `DISTINCTCOUNT(vw_dim_customers[customer_id])` | Total unique registered customers in scope. |
| **Total Orders** | `#,##0` | `DISTINCTCOUNT(vw_fact_orders[order_id])` | Count of all orders placed regardless of status. |
| **Realized Orders** | `#,##0` | `CALCULATE(DISTINCTCOUNT(vw_fact_order_items[order_id]), is_realized_sale = TRUE())` | Orders excluding `Cancelled` and `Returned` (filters by Product Category). |
| **Total Revenue** | `₹#,##0.00` | `CALCULATE(SUM(vw_fact_order_items[line_total_inr]), is_realized_sale = TRUE())` | Net realized INR revenue (reacts to Date, Geography, Segment & Product Category). |
| **Gross Order Value** | `₹#,##0.00` | `SUM(vw_fact_orders[total_amount])` | Total INR value before cancellations and returns. |
| **Total Products** | `#,##0` | `DISTINCTCOUNT(vw_dim_products[product_id])` | Distinct SKUs in catalog or filtered selection. |
| **Units Sold** | `#,##0` | `CALCULATE(SUM(vw_fact_order_items[quantity]), is_realized_sale = TRUE())` | Total product units sold across realized orders. |
| **Average Order Value** | `₹#,##0.00` | `DIVIDE([Total Revenue], [Realized Orders], 0)` | Mean realized INR value per order. |
| **Total Successful Payments** | `#,##0` | `CALCULATE(COUNTROWS(vw_fact_payments), payment_status = "Success")` | Count of settled payment transactions. |
| **Total Failed Payments** | `#,##0` | `CALCULATE(COUNTROWS(vw_fact_payments), payment_status = "Failed")` | Count of declined/failed payment attempts. |
| **Successful Payment Amount** | `₹#,##0.00` | `CALCULATE(SUM(vw_fact_payments[amount]), payment_status = "Success")` | Total INR settled through successful transactions. |
| **Payment Success Rate %** | `0.00%` | `DIVIDE([Total Successful Payments], COUNTROWS(vw_fact_payments), 0)` | Share of payment attempts that succeeded. |
| **New Customers** | `#,##0` | Customers with `CALCULATE([Realized Orders]) = 1` | One-time buyers who have placed a single realized order. |
| **New Customer Registrations** | `#,##0` | `CALCULATE(DISTINCTCOUNT(customer_id), USERELATIONSHIP(date_key, registration_date))` | Count of newly registered accounts in the selected period. |
| **Repeat Customers** | `#,##0` | Customers with `CALCULATE([Realized Orders]) >= 2` | Retained buyers with 2 or more realized orders. |
| **Active Buying Customers** | `#,##0` | Customers with `CALCULATE([Realized Orders]) >= 1` | Total customers with at least 1 realized order. |
| **Customer Retention Rate** | `0.00%` | `DIVIDE([Repeat Customers], [Active Buying Customers], 0)` | Percentage of active buyers who returned for repeat orders. |
| **Monthly Revenue** | `₹#,##0.00` | `CALCULATE([Total Revenue], DATESMTD(vw_dim_date[date_key]))` | Month-to-date realized revenue within the selected date context. |
| **Previous Month Revenue** | `₹#,##0.00` | `CALCULATE([Total Revenue], DATEADD(vw_dim_date[date_key], -1, MONTH))` | Prior calendar month realized revenue. |
| **Revenue Growth %** | `+0.00%;-0.00%;0.00%` | `DIVIDE([Total Revenue] - [Previous Month Revenue], [Previous Month Revenue])` | Month-over-Month (or period-over-period) revenue growth rate. |
| **Average Customer Spending** | `₹#,##0.00` | `DIVIDE([Total Revenue], [Active Buying Customers], 0)` | Average realized revenue per buying customer (Historical CLV). |
| **Customer Lifetime Value** | `₹#,##0.00` | `[Average Customer Spending]` | Historical realized lifetime spend per active customer. |
| **Purchase Frequency** | `0.00` | `DIVIDE([Realized Orders], [Active Buying Customers], 0)` | Average number of realized orders per active buyer. |
| **Total Interactions** | `#,##0` | `COUNTROWS(vw_fact_customer_interactions)` | Total customer service/engagement touchpoints. |
