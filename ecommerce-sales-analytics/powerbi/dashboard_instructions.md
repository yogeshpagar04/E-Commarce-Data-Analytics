# Power BI Dashboard Design & Implementation Guide

> **Note:** This guide documents the exact data import steps, data model, DAX measures, visual layout, and UX styling required to build the interactive dashboard in **Power BI Desktop** from the cleaned dataset. A `.pbix` file is **not** pre-generated in this repository; follow the steps below to assemble it locally in Power BI Desktop.

---

## 1. Importing Processed Data into Power BI Desktop

1. Open **Power BI Desktop**.
2. Click **Home -> Get data -> Text/CSV** (or **Excel workbook**).
3. Select `data/processed/ecommerce_sales_cleaned.csv` (or `ecommerce_sales_cleaned.xlsx`).
4. Click **Transform Data** to verify column types in Power Query Editor:
   - `Order ID`, `Customer ID`, `Product Name`, `Category`, `Subcategory`, `Region`, `Segment`, `Payment Method`: **Text**
   - `Order Date`: **Date**
   - `Sales`, `Profit`, `Discount`, `Profit Margin (%)`: **Decimal Number**
   - `Quantity`, `Order Year`, `Order Month`: **Whole Number**
   - `Is Synthetic`, `Is Outlier`: **True/False**
5. Rename the query to `ecommerce_sales`, then click **Close & Apply**.

---

## 2. Data Modeling & DAX Setup

1. Create the `Calendar` calculated table using the DAX script in [dax_measures.md](dax_measures.md#5-dedicated-calendar-table-dax-calculated-table).
2. In **Model view**, create a `1:*` (one-to-many, single direction) relationship:
   - `Calendar[Date]` -> `ecommerce_sales[Order Date]`
3. Right-click `Calendar` -> **Mark as date table** -> select `Date`.
4. Sort `Calendar[Month Name]` by `Calendar[Month Number]` so months appear chronologically (`Jan` to `Dec`) rather than alphabetically.
5. Create a dedicated `_Measures` display folder/table and add the measures from [dax_measures.md](dax_measures.md).
6. Format measures appropriately:
   - `Total Revenue`, `Total Profit`, `Average Order Value (AOV)`: Currency (`$#,##0` or `$#,##0.00`)
   - `Total Orders`, `Unique Customers`: Whole Number (`#,##0`)
   - `Profit Margin %`, `Revenue YoY Growth %`, `Repeat Customer Rate %`: Percentage (`0.0%`)

---

## 3. Recommended Dashboard Layout (16:9 Canvas — 1280 x 720)

### Color Palette (Modern Executive Theme)
- **Canvas Background:** `#F8FAFC` (Soft Slate)
- **Card / Visual Background:** `#FFFFFF` with subtle `#E2E8F0` border and `8px` corner radius
- **Primary Brand Accent:** `#1B365D` (Deep Navy)
- **Secondary Positive Accent:** `#008080` (Teal)
- **Warning / Margin Alert:** `#D97706` (Amber) / `#DC2626` (Coral Red for negative profit)

### Header & Slicers Bar (Top Strip)
- **Title Banner (Left):** `"E-Commerce Sales Analytics & Business Intelligence Dashboard"` with subtitle `"Synthetic Dataset | 2023 - 2025 Performance Overview"`
- **4 Interactive Slicers (Right / Top Row):**
  1. **Date Slicer:** `Calendar[Date]` (Between / Date Range slider)
  2. **Region Slicer:** `ecommerce_sales[Region]` (Dropdown or Horizontal Tile)
  3. **Category Slicer:** `ecommerce_sales[Category]` (Dropdown or Tile)
  4. **Customer Segment Slicer:** `ecommerce_sales[Segment]` (Dropdown or Tile)

### Row 1: Executive KPI Cards (4 Equal-Width Cards)
1. **Total Revenue** (`[Total Revenue]`) — with `[Revenue YoY Growth %]` as reference/callout label
2. **Total Profit** (`[Total Profit]`) — with `[Profit YoY Growth %]` callout
3. **Total Orders** (`[Total Orders]`) — with `[Unique Customers]` callout
4. **Average Order Value** (`[Average Order Value (AOV)]`) — with `[Profit Margin %]` callout

### Row 2: Trend & Geographic/Category Breakdown
- **Left (6 cols) — Monthly Revenue Trend (Line & Clustered Column or Area Chart):**
  - X-Axis: `Calendar[Year-Month]`
  - Y-Axis: `[Total Revenue]` and `[Total Profit]`
  - Tooltip: `[Total Orders]`, `[Profit Margin %]`, `[Revenue MoM Growth %]`
- **Center (3 cols) — Sales by Category (Clustered Bar Chart):**
  - Y-Axis: `ecommerce_sales[Category]`
  - X-Axis: `[Total Revenue]`, `[Total Profit]`
  - Data labels enabled (`$#.##M`)
- **Right (3 cols) — Sales by Region (Filled Map or Clustered Column Chart):**
  - Axis/Location: `ecommerce_sales[Region]`
  - Values: `[Total Revenue]` and `[Profit Margin %]`

### Row 3: Deep-Dive Product, Margin & Customer Visuals
- **Left (5 cols) — Top 10 Products by Revenue (Horizontal Bar Chart):**
  - Y-Axis: `ecommerce_sales[Product Name]`
  - X-Axis: `[Total Revenue]`
  - Filter pane on visual: `Product Name` -> **Top N -> Top 10 by `[Total Revenue]`**
  - Conditional color or tooltip showing `[Profit Margin %]`
- **Center (4 cols) — Profit Margin Analysis (Combo / Scatter or Column by Subcategory):**
  - X-Axis: `ecommerce_sales[Subcategory]` (or Discount Band)
  - Column Y-Axis: `[Total Profit]`
  - Line Y-Axis: `[Profit Margin %]`
- **Right (3 cols) — Customer Segment Analysis (Donut / Stacked Bar Chart):**
  - Legend: `ecommerce_sales[Segment]`
  - Values: `[Total Revenue]`
  - Detail tooltip: `[Average Order Value (AOV)]`, `[Repeat Customer Rate %]`

---

## 4. Interactivity & UX Polish
- Enable **Edit Interactions** so clicking a Category or Region cross-filters the Top 10 Products and Monthly Trend charts rather than highlighting.
- Add a **Reset Filters** button using a Power BI Bookmark so users can clear all slicers in one click.
- Add a **Drillthrough Page** (`Product & Customer Deep Dive`) allowing users to right-click any Category or Segment to inspect order-level rows.
