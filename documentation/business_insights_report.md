# CRM Business Insights Report (`crm_database`)

Based on the cleaned and validated Indian CRM dataset (`5,050` unique customers, `1,050` products, `10,500` orders, `21,999` line items, `10,774` payments, and `5,500` customer interactions).

---

## 1. Key Executive Metrics

| Metric | Value |
| :--- | :--- |
| **Total Unique Customers** | **5,050** across all 28 States & 8 Union Territories |
| **Active Realized Buyers** | **4,207** (83.31% with 1+ realized order; 4,420 / 87.52% placed any order) |
| **Repeat Customers (2+ realized orders)** | **2,673** (63.54% of realized buyers; 52.93% of all customers) |
| **One-Time Buyers (1 realized order)** | **1,534** |
| **Total Orders** | **10,500** (`9,046` active/fulfilled/in-progress; `1,454` cancelled/returned) |
| **Gross Order Value (All Orders)** | **₹44,62,27,293.00** (~₹44.62 Crore) |
| **Net Realized Revenue (Excl. Cancelled/Returned)** | **₹38,52,64,810.00** (~₹38.53 Crore) |
| **Average Order Value (AOV)** | **₹42,497.84** (gross) / **₹42,589.52** (net realized) |
| **Confirmed Settled Payments (`Success`)** | **₹35,54,38,653.00** across `8,325` transactions |

---

## 2. Revenue & Growth Trajectory

Net realized revenue grew consistently every year from 2020 through 2026 as the customer base compounded:

| Year | Realized Orders | Realized Revenue (INR) |
| :---: | :---: | :---: |
| 2020 | 110 | ₹60,64,552.00 |
| 2021 | 300 | ₹1,20,02,659.00 |
| 2022 | 573 | ₹2,83,04,616.00 |
| 2023 | 970 | ₹3,92,66,773.00 |
| 2024 | 1,443 | ₹5,95,01,094.00 |
| 2025 | 2,086 | ₹8,50,04,821.00 |
| 2026 (through Dec 8) | 3,564 | ₹15,51,20,295.00 |

---

## 3. Product Category Performance

High-ticket consumer technology and appliances drive **72.4%** of net realized revenue:

1. **Electronics**: ₹11,29,18,831.00 (29.31%)
2. **Smartphones & Accessories**: ₹9,13,26,136.00 (23.70%)
3. **Home Appliances**: ₹7,48,13,569.00 (19.42%)
4. **Sports & Fitness**: ₹3,73,32,756.00 (9.69%)
5. **Home & Kitchen**: ₹2,86,74,715.00 (7.44%)
6. **Footwear & Bags**: ₹1,42,70,434.00 (3.70%)
7. **Fashion & Ethnic Wear**: ₹1,27,43,789.00 (3.31%)
8. **Beauty & Personal Care**: ₹51,08,163.00 (1.33%)
9. **Books & Stationery**: ₹41,76,451.00 (1.08%)
10. **Groceries & Staples**: ₹38,99,966.00 (1.01%)

---

## 4. Order Status & Payment Insights

- **Fulfillment Rate**: `6,134` Completed (58.42%) + `1,500` Shipped (14.29%) = **72.70%** fulfilled; `806` Processing (7.68%) and `606` Pending (5.77%) are in-flight.
- **Cancellation & Return Leakage**: `858` Cancelled (8.17%) + `596` Returned (5.68%) = **13.85%** order reversal rate, representing **₹6,09,62,483.00** in unrealized gross order value.
- **Digital Payment Dominance**: **UPI** leads with `4,379` orders (**41.70%**), followed by **Credit Card** (`1,910`, 18.19%), **Debit Card** (`1,564`, 14.90%), **Cash on Delivery** (`1,105`, 10.52%), **Net Banking** (`891`, 8.49%), and **Wallet** (`651`, 6.20%).
- **Payment Settlement**: Out of `10,774` payment attempts, `8,325` (`77.27%`) succeeded, `1,008` (`9.36%`) were refunded, `721` (`6.69%`) are pending (mostly COD/in-flight), and `720` (`6.68%`) failed (including `274` orders that recovered via a successful retry).

---

## 5. Geographic & Segment Distribution

- **Pan-India Footprint**: All **28 States and 8 Union Territories** have active customer bases (`120–161` customers per state/UT). Top 5 states/UTs by customer count are **Jharkhand (161)**, **Chandigarh (157)**, **Delhi (155)**, **Dadra and Nagar Haveli and Daman and Diu (154)**, and **Lakshadweep (154)**.
- **Segment Revenue**:
  - **Regular** (`2,082` customers): ₹16,13,99,473.00
  - **Premium** (`1,082` customers): ₹7,98,49,773.00
  - **New** (`923` customers): ₹6,94,65,869.00
  - **At-Risk** (`542` customers): ₹4,17,54,632.00
  - **VIP** (`421` customers): ₹3,27,95,063.00

---

## 6. Customer Interactions & Support Channels

- **5,500 interactions** are balanced across types: `Feedback` (809), `Complaint` (808), `Loyalty Inquiry` (804), `Order Follow-up` (796), `Support Ticket` (768), `Return Request` (760), and `Product Inquiry` (755).
- **Digital-First Channels**: `Social Media` (963), `In-App Support` (958), and `WhatsApp` (924) together handle **51.7%** of all support volume ahead of `Phone` (911), `Live Chat` (881), and `Email` (863).

---

## 7. Actionable Business Recommendations

1. **Target the 542 `At-Risk` Customers (₹4.18 Cr Revenue Base)**: Launch automated WhatsApp/In-App win-back offers with UPI cashback incentives before churn deepens.
2. **Convert the 843 Non-Realized Customers & 1,534 One-Time Buyers**: Trigger a 14-day post-registration or post-first-order cross-sell campaign pairing **Smartphones & Accessories** with **Electronics** or **Home & Kitchen**.
3. **Reduce the 13.85% Cancellation/Return Rate**: Audit the `808` Complaints and `760` Return Requests by product category to identify sizing/damage issues in Fashion and Electronics, and encourage prepaid **UPI** over **Cash on Delivery** to cut cancellations.
4. **Upgrade VIP & Loyalty Tiers**: Since `Regular` and `New` segments currently exhibit high average spend comparable to `VIP`, tighten behavioral RFM tiering (`q16_customer_segmentation.sql`) so high-frequency, high-spend buyers automatically receive VIP perks.
