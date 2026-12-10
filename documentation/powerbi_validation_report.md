# Power BI CSV Dataset Validation Report (`customer_sales.csv`)

**Validation Date:** 2026-12-09  
**Target File:** `data/powerbi/customer_sales.csv`  
**Data Source Mode:** Local CSV direct import (No PostgreSQL connection in Power BI)

---

## 1. Structural & Data Quality Validation Results

| Validation Check | Observed Result | Status |
| :--- | :--- | :---: |
| All 14 required columns present in exact schema order | `transaction_id` .. `type_of_sale` (`14` columns) | **PASS** |
| Total transaction rows | `1,800` | **PASS** |
| Duplicate `transaction_id` values | `0` (`1,800` unique) | **PASS** |
| Missing / blank values across all columns | `0` | **PASS** |
| Unique customers (`customer_id`) | `720` (`20` per state/UT) | **PASS** |
| Indian States & Union Territories represented | `36` (all 28 States + 8 UTs) | **PASS** |
| Valid 5-region classification (`North`, `South`, `East`, `West`, `Central`) | `0` invalid values | **PASS** |
| Date format (`^\d{4}-\d{2}-\d{2}$`) | `0` invalid dates (`2023-01-01` .. `2026-12-08`) | **PASS** |
| `year`, `quarter`, `month` exact match with `date` | `0` mismatches | **PASS** |
| Positive `revenue` & `cost` in 2-decimal INR format (`^\d+\.\d{2}$`) | `0` non-positive or malformed rows | **PASS** |
| Exact profit calculation (`profit == revenue - cost`) | `0` mismatches | **PASS** |
| Valid `type_of_sale` (`Domestic` / `Export`) | `0` invalid values (`1,482` Domestic, `318` Export) | **PASS** |

---

## 2. Verified KPI Benchmarks (For Power BI Verification After Import)

Use these exact figures to verify your DAX measures once `data/powerbi/customer_sales.csv` is loaded into Power BI Desktop:

| KPI / Measure | Expected Power BI Result |
| :--- | :---: |
| **Total Revenue** | **₹2,93,91,000.90** |
| **Total Cost** | **₹2,23,84,294.68** |
| **Total Profit** | **₹70,06,706.22** |
| **Profit Margin %** | **23.84%** |
| **Total Transactions** | **1,800** |
| **Total Customers** | **720** |
| **Average Revenue per Transaction** | **₹16,328.33** |
| **Average Profit per Transaction** | **₹3,892.61** |
| **Domestic Revenue** | **₹2,34,83,525.00** |
| **Export Revenue** | **₹59,07,475.90** |
| **Domestic Sales %** | **79.90%** |
| **Export Sales %** | **20.10%** |
| **Monthly Revenue** *(unfiltered latest month: `2026-12`)* | **₹3,46,236.53** |

### Yearly Revenue & YoY Growth % Verification
- **2023**: `₹39,11,274.02` (`YoY`: blank)
- **2024**: `₹79,23,266.79` (`YoY`: `+102.58%`)
- **2025**: `₹89,24,371.22` (`YoY`: `+12.63%`)
- **2026** *(through Dec 8)*: `₹86,32,088.87` (`YoY`: `-3.28%`)

---

## 3. Conclusion

**READY FOR POWER BI DESKTOP CSV IMPORT** — All structural, formatting, geographic, and financial validations passed with zero errors.
