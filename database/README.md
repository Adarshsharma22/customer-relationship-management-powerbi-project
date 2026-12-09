# CRM Database (`crm_database`) — Step 1 Documentation

## Overview

This directory and accompanying SQL scripts implement **Step 1: CRM Database Design & Indian Dataset Generation** for the `Customer-Relationship-Management` project using **PostgreSQL**.

The database models an Indian retail/e-commerce CRM ecosystem with customer demographics across **all 28 Indian States and 8 Union Territories**, INR (`₹`) product pricing, orders, line items, multi-attempt payments, and customer service interactions.

---

## Folder Structure

```text
Customer-Relationship-Management/
├── database/
│   ├── generate_raw_data.py        # Reproducible synthetic Indian CRM dataset generator
│   └── README.md                   # Database design & dataset documentation
├── data/
│   ├── raw/                        # Unmodified raw CSV datasets (with seeded quality issues)
│   │   ├── customers_raw.csv
│   │   ├── products_raw.csv
│   │   ├── orders_raw.csv
│   │   ├── order_items_raw.csv
│   │   ├── payments_raw.csv
│   │   └── customer_interactions_raw.csv
│   └── cleaned/                    # Reserved for Step 2 cleaned CSV outputs
├── sql/
│   ├── schema/
│   │   ├── 01_create_database.sql
│   │   ├── 02_create_tables.sql
│   │   ├── 03_create_indexes.sql
│   │   ├── 04_create_staging_tables.sql
│   │   └── 05_import_raw_csv.sql
│   └── queries/
│       └── 01_data_quality_audit.sql
└── documentation/
    ├── er_diagram.md               # Mermaid ER diagram & cardinality table
    └── csv_import_guide.md         # Step-by-step psql & pgAdmin 4 import guide
```

---

## Database Schema (`crm_database`)

### Production Tables (`public` schema)

1. **`customers`** — Master customer profile table (`customer_id` PK, demographics, `+91` mobile, 6-digit PIN code, state/city, registration date, segment).
2. **`products`** — Product catalog (`product_id` PK, name, category, INR `price`).
3. **`orders`** — Order headers (`order_id` PK, `customer_id` FK, `order_date`, `order_status`, `payment_method`, INR `total_amount`).
4. **`order_items`** — Order line items (`order_item_id` PK, `order_id` FK, `product_id` FK, `quantity`, `unit_price`).
5. **`payments`** — Payment transactions (`payment_id` PK, `order_id` FK, `payment_date`, `payment_method`, `payment_status`, INR `amount`).
6. **`customer_interactions`** — Support/engagement log (`interaction_id` PK, `customer_id` FK, `interaction_date`, `interaction_type`, `interaction_channel`, `remarks`).

### Staging Tables (`raw_staging` schema)

Permissive `TEXT`-typed tables (`raw_staging.*_raw`) allow loading `data/raw/*.csv` directly into PostgreSQL without failing on dirty records before Step 2 cleaning.

---

## Generated Raw Dataset Summary (`data/raw/`)

All records are **100% fictional** and deterministically generated (`SEED = 42`) using Python's standard library (`database/generate_raw_data.py`).

| Raw CSV File | Row Count | Key Highlights |
| :--- | :---: | :--- |
| `customers_raw.csv` | **5,250** | Covers all **28 States & 8 Union Territories**, 6-digit PINs, `+91` phones, Indian names & emails |
| `products_raw.csv` | **1,050** | 10 retail categories priced in INR |
| `orders_raw.csv` | **10,500** | Linked to customer IDs with dates after registration |
| `order_items_raw.csv` | **21,999** | 1–4 line items per order linked to products |
| `payments_raw.csv` | **10,774** | Includes failed payment retries and refunds |
| `customer_interactions_raw.csv` | **5,500** | Multi-channel support touchpoints |

### Intentional Raw Data Quality Issues (Left Unchanged in `data/raw/`)

- **Missing values**: Blank `email`, `phone`, `age`, `gender`, `city`, `pincode`, `payment_method`, and `remarks`.
- **Duplicate customer records**: Duplicate `customer_id` rows (80) and duplicate customer profiles with matching emails/phones under new IDs.
- **Inconsistent capitalisation**: Mixed-case states, genders, segments, categories, and statuses (e.g., `male`, `FEMALE`, `upi`).
- **Extra spaces**: Leading, trailing, and double internal spaces in names, cities, and remarks.
- **Invalid email formats**: Missing `@`, missing TLD, internal spaces, or double dots.
- **Invalid mobile numbers**: Missing `+91`, leading `0`, short numbers, hyphens, or invalid starting digits (`1`–`5`).

---

## Quick Start

1. **(Optional) Regenerate Raw CSVs** (requires Python 3.10+, no external packages needed):
   ```powershell
   python database/generate_raw_data.py
   ```
2. **Create Database, Tables, Indexes & Import Raw CSVs**:
   Follow [documentation/csv_import_guide.md](../documentation/csv_import_guide.md).
3. **View ER Diagram**:
   See [documentation/er_diagram.md](../documentation/er_diagram.md).
