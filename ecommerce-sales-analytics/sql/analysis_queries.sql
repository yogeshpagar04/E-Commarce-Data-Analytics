-- ============================================================================
-- E-Commerce Sales Analytics & Business Intelligence Dashboard
-- MySQL 8.0+ Analytical Queries
-- Dataset: Synthetic E-Commerce Sales (Cleaned) -> data/processed/ecommerce_sales_cleaned.csv
-- ============================================================================

-- ----------------------------------------------------------------------------
-- 0. DATABASE & TABLE SETUP
-- ----------------------------------------------------------------------------
CREATE DATABASE IF NOT EXISTS ecommerce_analytics;
USE ecommerce_analytics;

DROP TABLE IF EXISTS ecommerce_sales;

CREATE TABLE ecommerce_sales (
    order_id          VARCHAR(25)     NOT NULL,
    order_date        DATE            NOT NULL,
    customer_id       VARCHAR(25)     NOT NULL,
    product_name      VARCHAR(150)    NOT NULL,
    category          VARCHAR(60)     NOT NULL,
    subcategory       VARCHAR(80)     NOT NULL,
    sales             DECIMAL(12, 2)  NOT NULL,
    quantity          INT             NOT NULL,
    discount          DECIMAL(5, 2)   NOT NULL,
    profit            DECIMAL(12, 2)  NOT NULL,
    region            VARCHAR(30)     NOT NULL,
    segment           VARCHAR(30)     NOT NULL,
    payment_method    VARCHAR(40)     NOT NULL,
    is_synthetic      BOOLEAN         NOT NULL DEFAULT TRUE,
    profit_margin_pct DECIMAL(8, 2)   NULL,
    is_outlier        BOOLEAN         NOT NULL DEFAULT FALSE,
    PRIMARY KEY (order_id),
    INDEX idx_order_date (order_date),
    INDEX idx_customer (customer_id),
    INDEX idx_category (category, subcategory),
    INDEX idx_region_segment (region, segment)
);

-- Optional CSV Import Command (MySQL Workbench / CLI with local_infile=1):
-- LOAD DATA LOCAL INFILE 'data/processed/ecommerce_sales_cleaned.csv'
-- INTO TABLE ecommerce_sales
-- FIELDS TERMINATED BY ',' ENCLOSED BY '"'
-- LINES TERMINATED BY '\n'
-- IGNORE 1 ROWS
-- (order_id, order_date, customer_id, product_name, category, subcategory,
--  sales, quantity, discount, profit, region, segment, payment_method,
--  @is_syn, profit_margin_pct, @is_out)
-- SET
--  is_synthetic = IF(@is_syn IN ('True','true','1'), 1, 0),
--  is_outlier   = IF(@is_out IN ('True','true','1'), 1, 0);


-- ============================================================================
-- 1. EXECUTIVE KPI SUMMARY
--    Total Revenue, Total Profit, Total Orders, Average Order Value (AOV)
-- ============================================================================
SELECT
    COUNT(DISTINCT order_id)                                AS total_orders,
    COUNT(DISTINCT customer_id)                             AS unique_customers,
    SUM(quantity)                                           AS total_units_sold,
    ROUND(SUM(sales), 2)                                    AS total_revenue,
    ROUND(SUM(profit), 2)                                   AS total_profit,
    ROUND(SUM(sales) / NULLIF(COUNT(DISTINCT order_id), 0), 2) AS average_order_value,
    ROUND((SUM(profit) / NULLIF(SUM(sales), 0)) * 100, 2)   AS overall_profit_margin_pct
FROM ecommerce_sales;


-- ============================================================================
-- 2. TOTAL REVENUE, PROFIT, ORDERS & AOV BY YEAR
-- ============================================================================
SELECT
    YEAR(order_date)                                        AS order_year,
    COUNT(DISTINCT order_id)                                AS total_orders,
    ROUND(SUM(sales), 2)                                    AS total_revenue,
    ROUND(SUM(profit), 2)                                   AS total_profit,
    ROUND(SUM(sales) / NULLIF(COUNT(DISTINCT order_id), 0), 2) AS average_order_value,
    ROUND((SUM(profit) / NULLIF(SUM(sales), 0)) * 100, 2)   AS profit_margin_pct
FROM ecommerce_sales
GROUP BY YEAR(order_date)
ORDER BY order_year;


-- ============================================================================
-- 3. MONTHLY SALES TRENDS (REVENUE, PROFIT, ORDERS, RUNNING TOTAL)
-- ============================================================================
WITH monthly_metrics AS (
    SELECT
        DATE_FORMAT(order_date, '%Y-%m')                    AS year_month_label,
        YEAR(order_date)                                    AS order_year,
        MONTH(order_date)                                   AS order_month,
        COUNT(DISTINCT order_id)                            AS total_orders,
        ROUND(SUM(sales), 2)                                AS monthly_revenue,
        ROUND(SUM(profit), 2)                               AS monthly_profit,
        ROUND((SUM(profit) / NULLIF(SUM(sales), 0)) * 100, 2) AS profit_margin_pct
    FROM ecommerce_sales
    GROUP BY DATE_FORMAT(order_date, '%Y-%m'), YEAR(order_date), MONTH(order_date)
)
SELECT
    year_month_label,
    total_orders,
    monthly_revenue,
    monthly_profit,
    profit_margin_pct,
    ROUND(SUM(monthly_revenue) OVER (
        PARTITION BY order_year
        ORDER BY order_month
    ), 2)                                                   AS ytd_cumulative_revenue,
    ROUND(
        ((monthly_revenue - LAG(monthly_revenue) OVER (ORDER BY year_month_label))
        / NULLIF(LAG(monthly_revenue) OVER (ORDER BY year_month_label), 0)) * 100,
        2
    )                                                       AS mom_revenue_growth_pct
FROM monthly_metrics
ORDER BY year_month_label;


-- ============================================================================
-- 4. YEAR-OVER-YEAR (YoY) GROWTH ANALYSIS
-- ============================================================================
WITH annual_sales AS (
    SELECT
        YEAR(order_date)                                    AS order_year,
        COUNT(DISTINCT order_id)                            AS total_orders,
        ROUND(SUM(sales), 2)                                AS total_revenue,
        ROUND(SUM(profit), 2)                               AS total_profit
    FROM ecommerce_sales
    GROUP BY YEAR(order_date)
)
SELECT
    order_year,
    total_orders,
    total_revenue,
    total_profit,
    LAG(total_revenue) OVER (ORDER BY order_year)           AS prev_year_revenue,
    ROUND(
        ((total_revenue - LAG(total_revenue) OVER (ORDER BY order_year))
        / NULLIF(LAG(total_revenue) OVER (ORDER BY order_year), 0)) * 100,
        2
    )                                                       AS yoy_revenue_growth_pct,
    ROUND(
        ((total_profit - LAG(total_profit) OVER (ORDER BY order_year))
        / NULLIF(LAG(total_profit) OVER (ORDER BY order_year), 0)) * 100,
        2
    )                                                       AS yoy_profit_growth_pct
FROM annual_sales
ORDER BY order_year;


-- ============================================================================
-- 5. TOP 10 PRODUCTS BY REVENUE (WITH PROFIT & RANKING)
-- ============================================================================
SELECT
    DENSE_RANK() OVER (ORDER BY SUM(sales) DESC)            AS revenue_rank,
    product_name,
    category,
    subcategory,
    COUNT(DISTINCT order_id)                                AS order_count,
    SUM(quantity)                                           AS units_sold,
    ROUND(SUM(sales), 2)                                    AS total_revenue,
    ROUND(SUM(profit), 2)                                   AS total_profit,
    ROUND((SUM(profit) / NULLIF(SUM(sales), 0)) * 100, 2)   AS profit_margin_pct
FROM ecommerce_sales
GROUP BY product_name, category, subcategory
ORDER BY total_revenue DESC
LIMIT 10;


-- ============================================================================
-- 6. MOST PROFITABLE CATEGORIES & SUBCATEGORIES
-- ============================================================================
-- 6a. Category Level
SELECT
    category,
    COUNT(DISTINCT order_id)                                AS total_orders,
    SUM(quantity)                                           AS units_sold,
    ROUND(SUM(sales), 2)                                    AS total_revenue,
    ROUND(SUM(profit), 2)                                   AS total_profit,
    ROUND((SUM(profit) / NULLIF(SUM(sales), 0)) * 100, 2)   AS profit_margin_pct,
    ROUND((SUM(sales) / SUM(SUM(sales)) OVER ()) * 100, 2)  AS revenue_share_pct
FROM ecommerce_sales
GROUP BY category
ORDER BY total_profit DESC;

-- 6b. Subcategory Level
SELECT
    category,
    subcategory,
    COUNT(DISTINCT order_id)                                AS total_orders,
    ROUND(SUM(sales), 2)                                    AS total_revenue,
    ROUND(SUM(profit), 2)                                   AS total_profit,
    ROUND((SUM(profit) / NULLIF(SUM(sales), 0)) * 100, 2)   AS profit_margin_pct
FROM ecommerce_sales
GROUP BY category, subcategory
ORDER BY total_profit DESC;


-- ============================================================================
-- 7. REGIONAL SALES PERFORMANCE
-- ============================================================================
SELECT
    region,
    COUNT(DISTINCT order_id)                                AS total_orders,
    COUNT(DISTINCT customer_id)                             AS unique_customers,
    ROUND(SUM(sales), 2)                                    AS total_revenue,
    ROUND(SUM(profit), 2)                                   AS total_profit,
    ROUND(SUM(sales) / NULLIF(COUNT(DISTINCT order_id), 0), 2) AS average_order_value,
    ROUND(AVG(discount) * 100, 2)                           AS avg_discount_pct,
    ROUND((SUM(profit) / NULLIF(SUM(sales), 0)) * 100, 2)   AS profit_margin_pct,
    ROUND((SUM(sales) / SUM(SUM(sales)) OVER ()) * 100, 2)  AS revenue_share_pct
FROM ecommerce_sales
GROUP BY region
ORDER BY total_revenue DESC;


-- ============================================================================
-- 8. CUSTOMER SEGMENTATION ANALYSIS
-- ============================================================================
SELECT
    segment,
    COUNT(DISTINCT customer_id)                             AS unique_customers,
    COUNT(DISTINCT order_id)                                AS total_orders,
    ROUND(SUM(sales), 2)                                    AS total_revenue,
    ROUND(SUM(profit), 2)                                   AS total_profit,
    ROUND(SUM(sales) / NULLIF(COUNT(DISTINCT order_id), 0), 2) AS average_order_value,
    ROUND(SUM(sales) / NULLIF(COUNT(DISTINCT customer_id), 0), 2) AS revenue_per_customer,
    ROUND((SUM(profit) / NULLIF(SUM(sales), 0)) * 100, 2)   AS profit_margin_pct
FROM ecommerce_sales
GROUP BY segment
ORDER BY total_revenue DESC;


-- ============================================================================
-- 9. REPEAT CUSTOMERS & RETENTION ANALYSIS
-- ============================================================================
-- 9a. Repeat vs One-Time Customer Summary
WITH customer_orders AS (
    SELECT
        customer_id,
        COUNT(DISTINCT order_id)                            AS order_count,
        ROUND(SUM(sales), 2)                                AS customer_ltv,
        ROUND(SUM(profit), 2)                               AS customer_profit,
        MIN(order_date)                                     AS first_order_date,
        MAX(order_date)                                     AS last_order_date
    FROM ecommerce_sales
    GROUP BY customer_id
)
SELECT
    CASE
        WHEN order_count = 1 THEN 'One-Time Customer'
        WHEN order_count BETWEEN 2 AND 4 THEN 'Repeat (2-4 Orders)'
        ELSE 'Loyal (5+ Orders)'
    END                                                     AS customer_tier,
    COUNT(*)                                                AS customer_count,
    ROUND((COUNT(*) / SUM(COUNT(*)) OVER ()) * 100, 2)      AS customer_share_pct,
    SUM(order_count)                                        AS total_orders,
    ROUND(SUM(customer_ltv), 2)                             AS total_revenue,
    ROUND((SUM(customer_ltv) / SUM(SUM(customer_ltv)) OVER ()) * 100, 2) AS revenue_share_pct,
    ROUND(AVG(customer_ltv), 2)                             AS avg_customer_ltv
FROM customer_orders
GROUP BY customer_tier
ORDER BY total_revenue DESC;

-- 9b. Top 10 Repeat Customers by Lifetime Revenue
SELECT
    customer_id,
    COUNT(DISTINCT order_id)                                AS total_orders,
    ROUND(SUM(sales), 2)                                    AS lifetime_revenue,
    ROUND(SUM(profit), 2)                                   AS lifetime_profit,
    MIN(order_date)                                         AS first_order_date,
    MAX(order_date)                                         AS last_order_date
FROM ecommerce_sales
GROUP BY customer_id
HAVING COUNT(DISTINCT order_id) > 1
ORDER BY lifetime_revenue DESC
LIMIT 10;


-- ============================================================================
-- 10. PROFIT MARGIN & DISCOUNT IMPACT ANALYSIS
-- ============================================================================
-- 10a. Profit Margin by Discount Band
SELECT
    CASE
        WHEN discount = 0 THEN 'No Discount (0%)'
        WHEN discount <= 0.10 THEN 'Low (1%-10%)'
        WHEN discount <= 0.20 THEN 'Moderate (11%-20%)'
        WHEN discount <= 0.30 THEN 'High (21%-30%)'
        ELSE 'Heavy (>30%)'
    END                                                     AS discount_band,
    COUNT(DISTINCT order_id)                                AS order_count,
    ROUND(SUM(sales), 2)                                    AS total_revenue,
    ROUND(SUM(profit), 2)                                   AS total_profit,
    ROUND((SUM(profit) / NULLIF(SUM(sales), 0)) * 100, 2)   AS profit_margin_pct,
    SUM(CASE WHEN profit < 0 THEN 1 ELSE 0 END)             AS loss_making_orders
FROM ecommerce_sales
GROUP BY discount_band
ORDER BY profit_margin_pct DESC;

-- 10b. Payment Method Performance
SELECT
    payment_method,
    COUNT(DISTINCT order_id)                                AS total_orders,
    ROUND(SUM(sales), 2)                                    AS total_revenue,
    ROUND(SUM(profit), 2)                                   AS total_profit,
    ROUND(SUM(sales) / NULLIF(COUNT(DISTINCT order_id), 0), 2) AS average_order_value
FROM ecommerce_sales
GROUP BY payment_method
ORDER BY total_revenue DESC;
