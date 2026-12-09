# CRM Data Quality & Cleaning Report (`crm_database`)

## 1. Executive Summary

All six raw datasets in `data/raw/` were audited, cleaned, standardised, deduplicated, and exported to `data/cleaned/` while keeping every file in `data/raw/` completely untouched. Referential integrity across all foreign keys was preserved by remapping merged duplicate customer IDs (`orders.customer_id` and `customer_interactions.customer_id`) to their canonical surviving `customer_id`.

---

## 2. Raw vs. Cleaned Row Counts

| Table | Raw Rows (`data/raw/`) | Cleaned Rows (`data/cleaned/`) | Rows Removed / Merged | Remapped / Repaired | Orphan Records |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `customers` | 5,250 | **5,050** | 200 (80 exact ID + 120 profile dups) | 81 emails & 101 phones repaired | N/A |
| `products` | 1,050 | **1,050** | 0 | Extra spaces & casing fixed | N/A |
| `orders` | 10,500 | **10,500** | 0 | 244 customer IDs remapped; 147 payment methods backfilled | **0** |
| `order_items` | 21,999 | **21,999** | 0 | Validated `qty > 0`, `unit_price > 0` | **0** |
| `payments` | 10,774 | **10,774** | 0 | Extra spaces & casing fixed; 274 valid retry attempts preserved | **0** |
| `customer_interactions` | 5,500 | **5,500** | 0 | 149 customer IDs remapped; 206 missing remarks filled | **0** |

---

## 3. Issues Detected & Cleaning Actions Applied

### 3.1 Duplicate Customer Records
- **Issue**: `customers_raw.csv` contained `80` duplicate rows sharing the same `customer_id`, plus `120` duplicate customer profiles assigned separate `customer_id`s (`5051`–`5170`) with matching email/phone and slight whitespace/casing drift.
- **Resolution**:
  - Pass 1 deduplicated identical `customer_id` rows by retaining the record with higher field completeness.
  - Pass 2 merged duplicate customer profiles by normalized `email`, `phone`, or identity signature (`first_name`, `last_name`, `state`, `registration_date`), keeping the lower canonical `customer_id` and enriching missing contact fields via survivorship.
  - Built a `duplicate_id -> canonical_id` mapping and updated **244 orders** and **149 interactions** so **zero orphan records** were created.

### 3.2 Missing Values
- **Customers**:
  - `106` missing `gender` values -> imputed as `'Prefer Not to Say'`.
  - `79` missing `city` values -> imputed with the primary city of that customer's state/UT.
  - `108` missing `pincode` values -> imputed with the official base 6-digit PIN code of that state/UT.
  - `137` missing `age` values -> preserved as `NULL` (avoids distorting average age analytics).
  - `136` missing `email` and `112` missing `phone` values -> preserved as `NULL` after checking for duplicates/repairability.
- **Orders**:
  - `147` missing `payment_method` values -> backfilled directly from the corresponding order's record in `payments_raw.csv`.
- **Customer Interactions**:
  - `206` missing `remarks` values -> populated with `'No remarks recorded'`.

### 3.3 Whitespace & Inconsistent Capitalisation
- **Issue**: Leading/trailing spaces and double internal spaces in `first_name` (`183`), `last_name` (`176`), `city` (`325`), `products.product_name` (`29`), `payments.payment_method` (`261`), and `customer_interactions.remarks` (`154`), plus mixed casing across `gender` (`152` non-standard), `state`, `customer_segment`, `category`, `order_status`, `payment_status`, and `interaction_channel`.
- **Resolution**: Collapsed whitespace (`TRIM` + regex `\s+ -> ' '`) and mapped categorical fields to strict canonical values (including all **36 official Indian States and Union Territories**).

### 3.4 Email & Indian Mobile Number Validation
- **Emails**: `81` malformed emails were deterministically repaired (e.g., removing internal spaces, collapsing `..` and `@@`). `226` missing or unrepairable emails (missing `@` or TLD) were set to `NULL` rather than fabricating addresses. All remaining non-null emails are lowercase, unique, and match `^[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}$`.
- **Mobile Numbers**: `101` non-standard numbers were repaired (prepending `+91` to 10-digit numbers, replacing leading `0` with `+91`, stripping hyphens/spaces). `213` missing or unrepairable numbers (7-digit truncated, starting with `1`–`5`, or containing `XX`) were set to `NULL`. All remaining non-null phones match `^\+91[6-9][0-9]{9}$`.

### 3.5 Dates, PIN Codes, Prices, Quantities & Transactions
- **Dates**: Standardised across all tables to ISO `YYYY-MM-DD`.
- **PIN Codes**: Validated against `^[1-9][0-9]{5}$` across all 36 States & UTs.
- **Prices & Quantities**: Verified `0` negative/zero prices in `products` and `order_items`, `0` non-positive quantities, and `0` negative amounts in `orders` and `payments`.
- **Order Totals & Transactions**: Reconciled `orders.total_amount` against `SUM(order_items.quantity * unit_price)` (`0` mismatches) and verified `0` duplicate payment transactions (`274` orders with two payment rows represent legitimate `Failed` retry + `Success` settlement records).

---

## 4. Post-Cleaning Verification

All cleaned CSVs passed automated referential integrity and constraint validation before PostgreSQL import (`sql/cleaning/02_import_cleaned_csv.sql` and `sql/cleaning/01_clean_staging_to_production.sql`).
