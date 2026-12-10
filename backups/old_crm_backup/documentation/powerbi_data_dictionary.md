# Power BI CSV Data Dictionary (`data/powerbi/`)

All 6 CSV files in `data/powerbi/` are UTF-8 encoded, use ISO `YYYY-MM-DD` dates, store Indian Rupee (`₹`) monetary fields with 2 decimal places, and match the validated PostgreSQL `CRM-DB` production tables 1:1.

---

## 1. `customers.csv` (5,050 rows)
Master customer dimension covering all 28 Indian States and 8 Union Territories.

| Column | Power BI Data Type | Key / Role | Nullable | Format / Allowed Values | Description |
| :--- | :--- | :---: | :---: | :--- | :--- |
| `customer_id` | Whole Number | **PK** | No | `1`–`5170` (unique) | Unique customer identifier. |
| `first_name` | Text | Attribute | No | Title Case | Customer's first name (fictional). |
| `last_name` | Text | Attribute | No | Title Case | Customer's last name (fictional). |
| `gender` | Text | Attribute | No | `Male`, `Female`, `Non-Binary`, `Prefer Not to Say` | Standardised customer gender. |
| `age` | Whole Number | Attribute | Yes (127 blanks) | `18`–`72` (blank -> `null`) | Customer age in years (`18–100`). |
| `email` | Text | Attribute | Yes (212 blanks) | Lowercase valid email or blank | Validated unique customer email address. |
| `phone` | Text | Attribute | Yes (198 blanks) | `^\+91[6-9][0-9]{9}$` or blank | Validated Indian mobile number (`+91`). |
| `state` | Text | Geo (`State or Province`) | No | 28 States + 8 Union Territories | Standardised Indian State or Union Territory. |
| `city` | Text | Geo (`City`) | No | Canonical city name | Customer city matching `state`. |
| `pincode` | Text *(keep as Text)* | Geo (`Postal Code`) | No | `^[1-9][0-9]{5}$` | Six-digit Indian PIN code. |
| `registration_date` | Date | Date Key (`FK -> DimDate`) | No | `YYYY-MM-DD` | Date customer registered on CRM platform. |
| `customer_segment` | Text | Attribute | No | `New`, `Regular`, `Premium`, `VIP`, `At-Risk` | Assigned CRM customer tier. |

---

## 2. `products.csv` (1,050 rows)
Product catalog priced in Indian Rupees (INR).

| Column | Power BI Data Type | Key / Role | Nullable | Format / Allowed Values | Description |
| :--- | :--- | :---: | :---: | :--- | :--- |
| `product_id` | Whole Number | **PK** | No | `1`–`1050` | Unique product SKU identifier. |
| `product_name` | Text | Attribute | No | Text | Product title including brand, item, variant, and SKU code. |
| `category` | Text | Attribute | No | 10 retail categories | Standardised product category (`Electronics`, `Home Appliances`, etc.). |
| `price` | Fixed Decimal / Decimal | Measure Source | No | `₹#,##0.00` (`> 0`) | Catalog unit price in INR. |

---

## 3. `orders.csv` (10,500 rows)
Customer order headers with INR order totals and payment preferences.

| Column | Power BI Data Type | Key / Role | Nullable | Format / Allowed Values | Description |
| :--- | :--- | :---: | :---: | :--- | :--- |
| `order_id` | Whole Number | **PK** | No | `1`–`10500` | Unique order identifier. |
| `customer_id` | Whole Number | **FK -> `customers`** | No | Valid `customer_id` | Customer who placed the order. |
| `order_date` | Date | **FK -> `DimDate`** | No | `YYYY-MM-DD` | Date the order was placed (`>= registration_date`). |
| `order_status` | Text | Attribute | No | `Completed`, `Shipped`, `Processing`, `Pending`, `Cancelled`, `Returned` | Current lifecycle status of the order. |
| `payment_method` | Text | Attribute | No | `UPI`, `Credit Card`, `Debit Card`, `Net Banking`, `Cash on Delivery`, `Wallet` | Primary payment method selected for the order. |
| `total_amount` | Fixed Decimal / Decimal | Measure Source | No | `₹#,##0.00` (`>= 0`) | Total order value in INR (`= SUM(quantity * unit_price)` of its items). |

---

## 4. `order_items.csv` (21,999 rows)
Granular line-item records linking orders to individual products and quantities.

| Column | Power BI Data Type | Key / Role | Nullable | Format / Allowed Values | Description |
| :--- | :--- | :---: | :---: | :--- | :--- |
| `order_item_id` | Whole Number | **PK** | No | `1`–`21999` | Unique order line-item identifier. |
| `order_id` | Whole Number | **FK -> `orders`** | No | Valid `order_id` | Parent order identifier. |
| `product_id` | Whole Number | **FK -> `products`** | No | Valid `product_id` | Purchased product SKU identifier. |
| `quantity` | Whole Number | Measure Source | No | Integer (`>= 1`) | Number of units purchased for this line item. |
| `unit_price` | Fixed Decimal / Decimal | Measure Source | No | `₹#,##0.00` (`> 0`) | Unit selling price in INR at purchase time. |

---

## 5. `payments.csv` (10,774 rows)
Payment attempt and settlement records (includes `274` orders with an initial `Failed` attempt followed by a retry).

| Column | Power BI Data Type | Key / Role | Nullable | Format / Allowed Values | Description |
| :--- | :--- | :---: | :---: | :--- | :--- |
| `payment_id` | Whole Number | **PK** | No | `1`–`10774` | Unique payment transaction identifier. |
| `order_id` | Whole Number | **FK -> `orders`** | No | Valid `order_id` | Associated order identifier. |
| `payment_date` | Date | Date (`FK -> DimDate` inactive) | No | `YYYY-MM-DD` | Date payment attempt occurred (`>= order_date`). |
| `payment_method` | Text | Attribute | No | `UPI`, `Credit Card`, `Debit Card`, `Net Banking`, `Cash on Delivery`, `Wallet` | Payment instrument used. |
| `payment_status` | Text | Attribute | No | `Success`, `Pending`, `Failed`, `Refunded` | Transaction settlement status. |
| `amount` | Fixed Decimal / Decimal | Measure Source | No | `₹#,##0.00` (`>= 0`) | Transaction amount in INR. |

---

## 6. `customer_interactions.csv` (5,500 rows)
Customer support, inquiry, complaint, feedback, and return touchpoints.

| Column | Power BI Data Type | Key / Role | Nullable | Format / Allowed Values | Description |
| :--- | :--- | :---: | :---: | :--- | :--- |
| `interaction_id` | Whole Number | **PK** | No | `1`–`5500` | Unique interaction identifier. |
| `customer_id` | Whole Number | **FK -> `customers`** | No | Valid `customer_id` | Customer involved in the interaction. |
| `interaction_date` | Date | Date (`FK -> DimDate` inactive) | No | `YYYY-MM-DD` | Date interaction took place (`>= registration_date`). |
| `interaction_type` | Text | Attribute | No | `Support Ticket`, `Product Inquiry`, `Complaint`, `Feedback`, `Return Request`, `Order Follow-up`, `Loyalty Inquiry` | Reason or category of touchpoint. |
| `interaction_channel` | Text | Attribute | No | `Phone`, `Email`, `WhatsApp`, `Live Chat`, `In-App Support`, `Social Media` | Channel through which customer contacted support. |
| `remarks` | Text | Attribute | No | Text (`No remarks recorded` if blank in raw) | Summary note for the interaction. |
