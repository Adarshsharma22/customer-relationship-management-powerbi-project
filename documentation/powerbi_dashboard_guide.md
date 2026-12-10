# Single-Table Power BI CSV Import & Dashboard Guide

**Data Source:** `data/powerbi/customer_sales.csv` (Local CSV — **Do NOT connect to PostgreSQL**)  
**Theme Files:** [powerbi/crm_theme_light.json](../powerbi/crm_theme_light.json) | [powerbi/crm_theme_dark.json](../powerbi/crm_theme_dark.json)  
**DAX Measures:** [powerbi/powerbi_dax_measures.dax](../powerbi/powerbi_dax_measures.dax)

---

## 1. CSV Import Instructions (Power BI Desktop)

1. Open **Microsoft Power BI Desktop**.
2. Click **Home -> Get data -> Text/CSV**.
3. Browse to `data/powerbi/customer_sales.csv` and click **Open**.
4. In the preview dialog:
   - **File Origin**: `65001: Unicode (UTF-8)`
   - **Delimiter**: `Comma`
   - **Data Type Detection**: `Based on entire dataset`
5. Click **Transform Data** to verify column data types in **Power Query Editor**:
   - `transaction_id`, `customer_id`, `year` -> **Whole Number**
   - `date` -> **Date**
   - `revenue`, `cost`, `profit` -> **Fixed decimal number** (Currency)
   - `customer_name`, `state`, `region`, `product`, `quarter`, `month`, `type_of_sale` -> **Text**
6. Click **Home -> Close & Apply**.

---

## 2. Model Setup, Theme & DAX Configuration

1. **Apply Consistent Theme**:
   - Go to **View -> Themes (dropdown) -> Browse for themes** -> select [powerbi/crm_theme_light.json](../powerbi/crm_theme_light.json) (or [powerbi/crm_theme_dark.json](../powerbi/crm_theme_dark.json)).
2. **Add the 3 Helper Calculated Columns** on `customer_sales` (**Data view -> New column**, copy from [powerbi/powerbi_dax_measures.dax](../powerbi/powerbi_dax_measures.dax)):
   - `Month Number = MONTH ( customer_sales[date] )`
   - `Year-Month = FORMAT ( customer_sales[date], "YYYY-MM" )`
   - `Year-Month Sort = customer_sales[year] * 100 + customer_sales[Month Number]`
3. **Configure Column Sorting, Categories & Formatting**:
   - Select `customer_sales[month]` -> **Column tools -> Sort by column -> `Month Number`**.
   - Select `customer_sales[Year-Month]` -> **Column tools -> Sort by column -> `Year-Month Sort`**.
   - Select `customer_sales[state]` -> **Data category -> `State or Province`**.
   - Select `transaction_id`, `customer_id`, `year` -> **Summarization -> `Don't summarize`**.
   - Format `revenue`, `cost`, `profit` as **`₹#,##0.00`** (Currency -> English (India)).
4. **Create the 14 DAX Measures**:
   - Create all 14 measures from [powerbi/powerbi_dax_measures.dax](../powerbi/powerbi_dax_measures.dax) (either directly on `customer_sales` or in a clean `_Measures` container table via **Enter data**).
   - Verify KPI totals against [documentation/powerbi_validation_report.md](powerbi_validation_report.md) (`Total Revenue = ₹2,93,91,000.90`, `Total Profit = ₹70,06,706.22`, `Profit Margin % = 23.84%`, `Total Customers = 720`, `Total Transactions = 1,800`).

---

## 3. Recommended Dashboard Layout & Design Rules

- **Canvas Size**: `16:9` (`1280 x 720 px`), clean margins (`16 px` outer padding, `12 px` card gaps).
- **Visual Budget**: Strictly **5–7 visuals per page** (no cluttered grids, no duplicate charts, no unnecessary raw tables).
- **Interactive Filters (All 4 Pages)**: Add **`year`**, **`region`**, **`product`**, and **`type_of_sale`** to the Power BI **Filters on all pages** pane (keeps the visual canvas clean and avoids slicer bloat; optionally expose `Year` and `Type of Sale` as compact synced dropdowns in the header).

```text
+-----------------------------------------------------------------------+
|  [ PAGE TITLE ]                        [Filters: Year | Region | ...] |
+----------------+----------------+----------------+--------------------+
|  KPI Card 1    |  KPI Card 2    |  KPI Card 3    |  KPI Card 4        |
+----------------+----------------+----------------+--------------------+
|  Primary Trend / Map Visual (60%)      |  Breakdown Visual (40%)      |
+----------------------------------------+------------------------------+
|  Secondary Comparison Chart (50%)      |  Channel / Ranking (50%)     |
+----------------------------------------+------------------------------+
```

---

## 4. Page-by-Page Build Blueprint (4 Pages)

### PAGE 1: `Sales Overview` *(7 Visuals)*
1. **KPI Card 1**: `[Total Revenue]` (`₹2,93,91,000.90`)
2. **KPI Card 2**: `[Total Cost]` (`₹2,23,84,294.68`)
3. **KPI Card 3**: `[Total Profit]` (`₹70,06,706.22`)
4. **KPI Card 4**: `[Profit Margin %]` (`23.84%`)
5. **Line Chart — `Monthly Revenue Trend`** *(Bottom-left, wide)*:
   - X-axis: `customer_sales[Year-Month]`
   - Y-axis: `[Total Revenue]`
   - Tooltips: `[Total Transactions]`, `[Average Revenue per Transaction]`
6. **Clustered Column Chart — `Revenue vs Profit by Year`** *(Bottom-middle)*:
   - X-axis: `customer_sales[year]`
   - Y-axis: `[Total Revenue]` and `[Total Profit]`
   - Tooltips: `[Profit Margin %]`, `[Year-over-Year Revenue Growth %]`
7. **Donut Chart — `Domestic vs Export Sales`** *(Bottom-right)*:
   - Legend: `customer_sales[type_of_sale]`
   - Values: `[Total Revenue]` (Detail labels: Category + Value + `% of total` — displays `79.90%` Domestic vs `20.10%` Export)

---

### PAGE 2: `Customer Analysis` *(5 Visuals)*
1. **KPI Card — `Total Customers`** *(Top-left)*: `[Total Customers]` (`720`) + **KPI Card 2 — `Avg Revenue per Transaction`** *(Top-right)*: `[Average Revenue per Transaction]` (`₹16,328.33`) *(or combine into 1 Multi-row/New Card visual to keep total = 5 visuals)*
2. **Clustered Bar Chart — `Customers by Region`**:
   - Y-axis: `customer_sales[region]` | X-axis: `[Total Customers]` (East `260`, North `200`, South `140`, West `80`, Central `40`)
3. **Clustered Bar Chart — `Customers by State`**:
   - Y-axis: `customer_sales[state]` | X-axis: `[Total Customers]` (confirms `20` per State/UT across all `36`)
4. **Horizontal Bar Chart — `Top 10 Customers by Revenue`**:
   - Y-axis: `customer_sales[customer_name]` (or `customer_id` + `customer_name`)
   - X-axis: `[Total Revenue]`
   - Visual Filter: **Top N = 10 by `[Total Revenue]`**
   - Tooltips: `customer_sales[state]`, `[Total Transactions]`, `[Total Profit]`
5. **Clustered Column Chart — `Customer Revenue Distribution (Revenue vs Transactions by Customer)`** *(or Scatter Chart)*:
   - Use **Scatter Chart**: Details = `customer_sales[customer_id]`, X-axis = `[Total Transactions]`, Y-axis = `[Total Revenue]`, Legend = `customer_sales[region]` — clearly visualizes single vs multi-purchase customer spend spread!

---

### PAGE 3: `Product Analysis` *(6 Visuals)*
1. **KPI Card 1**: `[Average Revenue per Transaction]` (`₹16,328.33`)
2. **KPI Card 2**: `[Average Profit per Transaction]` (`₹3,892.61`)
3. **Horizontal Bar Chart — `Top 10 Products by Revenue`**:
   - Y-axis: `customer_sales[product]`
   - X-axis: `[Total Revenue]`
   - Visual Filter: **Top N = 10 by `[Total Revenue]`**
4. **Treemap — `Revenue by Product`**:
   - Category: `customer_sales[product]` | Values: `[Total Revenue]` | Tooltips: `[Profit Margin %]`, `[Total Transactions]`
5. **Horizontal Bar Chart — `Profit by Product (Top 10)`**:
   - Y-axis: `customer_sales[product]` | X-axis: `[Total Profit]` | Visual Filter: **Top N = 10 by `[Total Profit]`**
6. **Scatter Chart — `Product Performance Comparison (Revenue vs Profit Margin)`**:
   - Details: `customer_sales[product]`
   - X-axis: `[Total Revenue]`
   - Y-axis: `[Profit Margin %]`
   - Size: `[Total Transactions]`
   - Color: `[Total Profit]` (or `type_of_sale`) — immediately highlights high-revenue/high-margin stars vs low-margin SKUs.

---

### PAGE 4: `Regional & Time Analysis` *(6 Visuals)*
1. **Filled Map — `India State-wise Revenue Map`**:
   - Location: `customer_sales[state]`
   - Color saturation: `[Total Revenue]`
   - Tooltips: `[Total Profit]`, `[Total Customers]`, `[Total Transactions]`
2. **Clustered Bar Chart — `Regional Sales Comparison`**:
   - Y-axis: `customer_sales[region]` | X-axis: `[Total Revenue]` & `[Total Profit]`
3. **Clustered Column Chart — `Quarterly Revenue`**:
   - X-axis: `customer_sales[quarter]` (`Q1`–`Q4`, optionally drillable from `year`) | Y-axis: `[Total Revenue]`
4. **Line Chart — `Monthly Revenue Trend (Seasonality)`**:
   - X-axis: `customer_sales[month]` (sorted Jan–Dec via `Month Number`) | Legend: `customer_sales[year]` | Y-axis: `[Total Revenue]`
5. **Line & Clustered Column Chart — `Yearly Revenue & YoY Growth %`**:
   - X-axis: `customer_sales[year]`
   - Column Y-axis: `[Total Revenue]`
   - Line Y-axis: `[Year-over-Year Revenue Growth %]`
6. **100% Stacked Bar Chart — `Domestic vs Export Share by Region`**:
   - Y-axis: `customer_sales[region]`
   - Legend: `customer_sales[type_of_sale]`
   - X-axis: `[Total Revenue]` (shows Domestic vs Export mix per Indian region)

---

## 5. Refreshing Data Later

Whenever `data/powerbi/customer_sales.csv` is regenerated:
1. Open your `.pbix` in Power BI Desktop.
2. Click **Home -> Refresh**.
3. Save the updated `.pbix` file.
