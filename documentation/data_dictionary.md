# Single-Table CRM Data Dictionary (`customer_sales`)

**Database:** `CRM-DB` (PostgreSQL 18.6)  
**Table:** `public.customer_sales` *(sole active table in `CRM-DB`)*  
**CSVs:** `data/raw/customer_sales_raw.csv`, `data/cleaned/customer_sales_cleaned.csv`, `data/powerbi/customer_sales.csv`  
**Currency Convention:** All monetary values (`revenue`, `cost`, `profit`) are stored in **Indian Rupees (INR, ₹)** to 2 decimal places. For **Export** transactions, values represent **INR-equivalent** amounts converted at booking.

---

## 1. Column Definitions (14 Columns)

| # | Column Name | PostgreSQL Type | Power BI Type | Constraints | Description & Rules |
| :---: | :--- | :--- | :--- | :--- | :--- |
| 1 | `transaction_id` | `INTEGER` | Whole Number | `PRIMARY KEY`, `NOT NULL` | Unique transaction identifier (`1`–`1800`). |
| 2 | `customer_id` | `INTEGER` | Whole Number | `NOT NULL`, Indexed | Unique customer identifier (`1`–`720`; 20 per state/UT). |
| 3 | `customer_name` | `VARCHAR(120)` | Text | `NOT NULL` | Fictional Indian customer full name (`First Last`). |
| 4 | `state` | `VARCHAR(60)` | Text (`State or Province`) | `NOT NULL`, Indexed | Official name of Indian State (28) or Union Territory (8). |
| 5 | `region` | `VARCHAR(20)` | Text | `NOT NULL`, `CHECK`, Indexed | One of 5 regions: `North`, `South`, `East`, `West`, `Central`. |
| 6 | `date` | `DATE` | Date | `NOT NULL`, Indexed | Transaction date (`2023-01-01` to `2026-12-08`, ISO `YYYY-MM-DD`). |
| 7 | `product` | `VARCHAR(150)` | Text | `NOT NULL` | Product name across 8 retail categories (40 distinct SKUs). |
| 8 | `revenue` | `NUMERIC(12, 2)` | Fixed Decimal | `NOT NULL`, `CHECK (revenue > 0)` | Selling amount in INR (or INR equivalent for Export). |
| 9 | `cost` | `NUMERIC(12, 2)` | Fixed Decimal | `NOT NULL`, `CHECK (cost > 0)` | Product/fulfillment cost in INR (or INR equivalent for Export). |
| 10 | `profit` | `NUMERIC(12, 2)` | Fixed Decimal | `NOT NULL`, `CHECK (profit = revenue - cost)` | Net profit (`revenue - cost`). Negative values occur only in controlled clearance/freight-surge loss scenarios. |
| 11 | `year` | `SMALLINT` | Whole Number | `NOT NULL`, `CHECK (year = EXTRACT(YEAR FROM date))` | Calendar year extracted directly from `date` (`2023`–`2026`). |
| 12 | `quarter` | `CHAR(2)` | Text | `NOT NULL`, `CHECK (IN 'Q1'..'Q4')` | Calendar quarter (`Q1`–`Q4`) derived directly from `date`. |
| 13 | `month` | `VARCHAR(15)` | Text | `NOT NULL`, `CHECK (January..December)` | Full English month name derived directly from `date`. |
| 14 | `type_of_sale` | `VARCHAR(20)` | Text | `NOT NULL`, `CHECK (IN 'Domestic','Export')`, Indexed | Channel classification: `Domestic` (within India) or `Export` (international, stored in INR equivalent). |

---

## 2. Indian Regional Classification (All 28 States & 8 Union Territories)

Every state/UT maps deterministically to **exactly one** of the 5 regions (`North`, `South`, `East`, `West`, `Central`). The 7 Northeast states and Andaman & Nicobar Islands are grouped under **East** alongside West Bengal, Bihar, Jharkhand, Odisha, and Sikkim to maintain the strict 5-region taxonomy.

| Region | States & Union Territories Included | Count |
| :--- | :--- | :---: |
| **North** | Chandigarh, Delhi, Haryana, Himachal Pradesh, Jammu and Kashmir, Ladakh, Punjab, Rajasthan, Uttar Pradesh, Uttarakhand | 10 |
| **South** | Andhra Pradesh, Karnataka, Kerala, Lakshadweep, Puducherry, Tamil Nadu, Telangana | 7 |
| **East** | Andaman and Nicobar Islands, Arunachal Pradesh, Assam, Bihar, Jharkhand, Manipur, Meghalaya, Mizoram, Nagaland, Odisha, Sikkim, Tripura, West Bengal | 13 |
| **West** | Dadra and Nagar Haveli and Daman and Diu, Goa, Gujarat, Maharashtra | 4 |
| **Central** | Chhattisgarh, Madhya Pradesh | 2 |
| **Total** | **28 Indian States + 8 Union Territories** | **36** |
