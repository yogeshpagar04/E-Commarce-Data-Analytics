# E-Commerce Sales Analytics — Business Insights & Strategic Recommendations

> **Dataset Disclosure:** All findings below are derived strictly from the cleaned **synthetic** e-commerce dataset (`data/processed/ecommerce_sales_cleaned.csv`, **11,882 orders** across **2,191 unique customers** from **2023-01-01 to 2025-12-31**). Every figure matches the verified outputs of `python/sales_analysis.py` and `sql/analysis_queries.sql`.

---

## Executive Snapshot

| KPI | Verified Value |
| :--- | :--- |
| **Total Revenue** | **$8,282,108.69** |
| **Total Profit** | **$1,328,813.34** |
| **Overall Profit Margin** | **16.04%** |
| **Total Orders** | **11,882** |
| **Unique Customers** | **2,191** |
| **Total Units Sold** | **27,552** |
| **Average Order Value (AOV)** | **$697.03** (Median: $264.38) |
| **Loss-Making Orders** | **931** (7.84% of orders) |
| **Repeat Customer Rate** | **81.74%** (generating 96.51% of revenue) |

---

## Key Business Insights (Data-Derived)

### 1. Sustained Multi-Year Revenue & Margin Expansion
- Annual revenue grew from **$2,276,636.01** (3,337 orders) in **2023** to **$2,817,831.53** (**+23.77% YoY**) in **2024**, and reached **$3,187,641.15** (**+13.12% YoY**, 4,550 orders) in **2025**.
- Profit scaled even faster than revenue—rising **+24.16% YoY** in 2024 ($449,386.10) and **+15.15% YoY** in 2025 ($517,484.73)—as overall profit margin expanded from **15.90%** (2023) to **16.23%** (2025).

### 2. Strong Q4 Seasonal Revenue Surge Paired with Holiday Margin Compression
- Aggregated across 2023–2025, **Q4 (Oct–Dec)** generates **$2,549,592.71 (30.78% of total revenue)**, with **December** ($895,023.26) delivering **1.92x** the revenue of **February** ($466,580.30). The single highest-revenue month was **October 2025** ($342,377.14 revenue; $57,741.06 profit).
- However, November and December consistently experience margin compression (e.g., **12.29%** in Dec 2023 and **13.74%** in Dec 2024 vs. **16.5%–18.1%** in Q1–Q3) due to elevated promotional discounting.

### 3. Technology Drives Over Three-Quarters of Revenue and 80% of Profit
- **Technology** leads all categories with **$6,320,590.52 (76.32% of revenue)** and **$1,063,732.06 (80.05% of total profit)** across 5,131 orders at a healthy **16.83%** margin.
- Within Technology, **Laptops & Computers** alone generates **$3,331,205.95** (40.22% of company revenue) and **$555,916.97** in profit, while **Accessories & Peripherals** achieves a standout **22.14%** profit margin.

### 4. Office Supplies Delivers Highest Margin Efficiency Despite Small Ticket Size
- **Office Supplies** accounts for **35.80% of total orders** (4,254 orders) but only **3.69% of revenue** ($305,823.24).
- Despite its small order sizes, it achieves the **highest category profit margin at 28.17%** ($86,137.54 profit), led by **Binders & Organization (28.86%)** and **Writing & Art (28.74%)**.

### 5. Furniture Underperforms on Profitability, Dragged by Storage & Bookcases
- **Furniture** contributes **$1,655,694.93 (19.99% of revenue)** across 2,497 orders, yet yields only **$178,943.74 (13.47% of total profit)** at a **10.81%** margin.
- **Storage & Bookcases** is the weakest subcategory across the entire catalog, earning an **8.79%** profit margin ($26,860.29 profit on $305,655.78 sales), while Furniture carries the highest category average discount (**10.76%**).

### 6. Heavy Discounting (>20%) Directly Erodes Margins and Causes 85.8% of Losses
- Discount rate and profit margin exhibit a strong negative correlation (**r = -0.6837**).
- Performance across discount bands reveals a sharp profitability cliff:
  - **0% Discount (4,525 orders):** **22.82%** margin ($814,196.02 profit; 0.29% loss rate).
  - **1%–10% Discount (3,342 orders):** **16.65%** margin ($384,630.37 profit; 0.24% loss rate).
  - **11%–20% Discount (2,134 orders):** **10.27%** margin ($143,940.51 profit; 5.20% loss rate).
  - **21%–30% Discount (1,087 orders):** Margin collapses to **2.28%** ($14,100.17 profit), with **29.90%** (325 orders) losing money.
  - **>30% Discount (794 orders):** Net negative **-7.31%** margin (**-$28,053.73 total loss**), with **59.70%** (474 of 794 orders) unprofitable.
- Orders with **>20% discount** account for **799 of the 931 loss-making orders (85.82%)**.

### 7. High Revenue Concentration in Flagship Computing & Mobile SKUs
- The top two products—**WorkStation Tower X200** ($1,277,705.19 revenue; $235,470.08 profit; 18.43% margin) and **ProBook 15 Ultra Laptop** ($1,045,093.73 revenue; $183,965.23 profit; 17.60% margin)—generate **$2,322,798.92 (28.05% of total revenue)**.
- Eight of the Top 10 revenue products belong to Technology; the remaining two are Furniture desks (**Apex Dual-Motor Standing Desk** at $370,453.70 and **OakCraft Executive Desk** at $330,117.50). Notably, **Chromebook Flex 11** ranks #10 in revenue ($305,783.76) but yields only a **9.80%** margin.

### 8. West Leads in Both Scale & Margin; South Trails Due to Over-Discounting
- **West** is the top-performing region with **$2,483,851.21 (29.99% revenue share)**, **$455,482.68 profit**, highest AOV (**$735.74**), highest margin (**18.34%**), and lowest average discount (**9.79%**).
- **East** ($2,154,640.89 revenue; **17.34%** margin) generates **$59,046.59 more profit** than **Central** ($2,229,577.95 revenue; **14.11%** margin), despite lower gross sales.
- **South** lags in both revenue (**$1,414,038.64**, 17.07% share) and margin (**13.09%**, $185,116.81 profit), driven by the highest regional discount average (**11.42%**).

### 9. Corporate Buyers Outperform Consumer Revenue Through Higher AOV & Account Value
- Although **Consumer** accounts for the largest customer base (1,299 unique buyers; 5,760 orders), **Corporate** (805 buyers; 3,943 orders) generates the highest revenue (**$3,657,919.06**, **44.17% share**) and profit (**$594,504.17**).
- Corporate buyers average **$927.70 per order** (**64.6% above** Consumer's $563.45 AOV) and **$4,544.00 in revenue per customer** (vs. $2,498.42 for Consumer and $2,534.45 for Home Office).

### 10. Repeat & Loyal Customers Anchor 96.5% of Business Revenue
- Repeat customers (2+ orders) make up **81.74%** of the customer base (1,791 of 2,191) and drive **96.51%** of total revenue.
- Specifically, **Loyal (5+ Orders)** buyers (645 customers; **29.44%** of base) generate **$5,723,328.34 (69.10% of revenue)** with an average Lifetime Value (LTV) of **$8,873.38**—more than **12.3x** the LTV of **One-Time Customers** ($721.61).

### 11. Credit Cards & UPI Dominate Checkout, While COD Shows Highest Order Value
- **Credit Card** (38.65% of orders; $3,180,607.73) and **UPI / Digital Wallet** (27.13% of orders; $2,255,336.43) process **65.78%** of all transactions.
- **Cash on Delivery (COD)** accounts for just **6.01%** of orders (714) but carries the highest AOV (**$748.24** vs. $692.64 for Credit Card).

---

## Visual Summary Gallery

- [Monthly Revenue & Profit Trend](figures/01_monthly_sales_trend.png)
- [Category & Subcategory Performance](figures/02_category_performance.png)
- [Regional Revenue & Profit Margin](figures/03_regional_revenue.png)
- [Profit Distribution & Discount Impact](figures/04_profit_distribution.png)
- [Customer Segmentation & Retention](figures/05_customer_segmentation.png)

---

## Actionable Business Recommendations

1. **Cap Promotional Discounts at 20% Without Manager Approval:**
   - Discounts above 20% destroy margin (2.28% at 21–30%; -7.31% above 30%) and cause **85.82%** of all loss-making orders. Replace flat 25%–40% markdowns with tiered thresholds (e.g., max 15% on hardware, or bundle high-margin Accessories at 22.14% margin).
2. **Shift Q4 Holiday Campaigns from Deep Price Cuts to Value Bundles:**
   - Pair high-demand **Laptops & Smartphones** with **Accessories & Peripherals** (22.14% margin) or **Office Supplies** (28.17% margin) during Nov–Dec peaks to protect Q4 profitability while maintaining order momentum.
3. **Audit Pricing & Fulfillment Costs in South and Central Regions:**
   - Reduce average discount rates in **South (11.42%)** and **Central (10.76%)** closer to West/East levels (~9.8%), which could lift regional profit margins by 2–4 percentage points.
4. **Restructure Furniture & Storage/Bookcases Merchandising:**
   - Review vendor costs and shipping/discount policies on **Storage & Bookcases (8.79% margin)** and **Chromebook Flex 11 (9.80% margin)**; consider minimum order quantities or freight-sharing for bulky furniture items.
5. **Expand B2B Corporate Account Management & Tiered Loyalty Programs:**
   - Because Corporate buyers spend **$4,544/customer** and Loyal (5+ order) buyers drive **69.10% of revenue**, launch a dedicated B2B account portal and second-order conversion incentives for the 400 One-Time Customers ($721.61 LTV).
6. **Optimize Inventory & Checkout Around High-Performing Channels:**
   - Pre-position inventory for the Top 10 SKUs ahead of Q4 (Oct–Dec), and introduce instant-discount or cashback nudges on **UPI / Digital Wallet** and **Credit Card** to shift high-ticket **COD ($748.24 AOV)** orders toward lower-risk prepaid checkout.
