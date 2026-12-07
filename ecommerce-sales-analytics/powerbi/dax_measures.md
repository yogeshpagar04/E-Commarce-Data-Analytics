# Power BI DAX Measures Reference

All measures below assume the cleaned dataset (`data/processed/ecommerce_sales_cleaned.csv`) is loaded into Power BI Desktop as the **`ecommerce_sales`** table, paired with a dedicated **`Calendar`** date table (`Calendar[Date]` linked to `ecommerce_sales[Order Date]`).

---

## 1. Core Executive KPI Measures

```dax
Total Revenue =
SUM( ecommerce_sales[Sales] )
```

```dax
Total Profit =
SUM( ecommerce_sales[Profit] )
```

```dax
Total Orders =
DISTINCTCOUNT( ecommerce_sales[Order ID] )
```

```dax
Average Order Value (AOV) =
DIVIDE( [Total Revenue], [Total Orders], 0 )
```

```dax
Total Units Sold =
SUM( ecommerce_sales[Quantity] )
```

```dax
Unique Customers =
DISTINCTCOUNT( ecommerce_sales[Customer ID] )
```

---

## 2. Profitability & Discount Measures

```dax
Profit Margin % =
DIVIDE( [Total Profit], [Total Revenue], 0 )
```

```dax
Average Discount % =
AVERAGE( ecommerce_sales[Discount] )
```

```dax
Loss-Making Orders =
CALCULATE(
    DISTINCTCOUNT( ecommerce_sales[Order ID] ),
    ecommerce_sales[Profit] < 0
)
```

```dax
Loss-Making Order Rate % =
DIVIDE( [Loss-Making Orders], [Total Orders], 0 )
```

---

## 3. Time-Intelligence & Growth Measures

> **Prerequisite:** Mark the `Calendar` table as a Date Table (`Table tools -> Mark as date table -> Calendar[Date]`).

```dax
Revenue PY =
CALCULATE(
    [Total Revenue],
    SAMEPERIODLASTYEAR( 'Calendar'[Date] )
)
```

```dax
Revenue YoY Growth % =
DIVIDE(
    [Total Revenue] - [Revenue PY],
    [Revenue PY],
    BLANK()
)
```

```dax
Profit PY =
CALCULATE(
    [Total Profit],
    SAMEPERIODLASTYEAR( 'Calendar'[Date] )
)
```

```dax
Profit YoY Growth % =
DIVIDE(
    [Total Profit] - [Profit PY],
    [Profit PY],
    BLANK()
)
```

```dax
Revenue MoM Growth % =
VAR PrevMonthRevenue =
    CALCULATE(
        [Total Revenue],
        DATEADD( 'Calendar'[Date], -1, MONTH )
    )
RETURN
    DIVIDE( [Total Revenue] - PrevMonthRevenue, PrevMonthRevenue, BLANK() )
```

```dax
YTD Revenue =
TOTALYTD( [Total Revenue], 'Calendar'[Date] )
```

---

## 4. Customer Retention & Product Ranking Measures

```dax
Repeat Customers =
COUNTROWS(
    FILTER(
        VALUES( ecommerce_sales[Customer ID] ),
        CALCULATE( DISTINCTCOUNT( ecommerce_sales[Order ID] ) ) > 1
    )
)
```

```dax
Repeat Customer Rate % =
DIVIDE( [Repeat Customers], [Unique Customers], 0 )
```

```dax
Revenue Share % =
DIVIDE(
    [Total Revenue],
    CALCULATE( [Total Revenue], ALL( ecommerce_sales ) ),
    0
)
```

```dax
Product Revenue Rank =
RANKX(
    ALL( ecommerce_sales[Product Name] ),
    [Total Revenue],
    ,
    DESC,
    DENSE
)
```

```dax
Top 10 Products Revenue =
IF(
    [Product Revenue Rank] <= 10,
    [Total Revenue],
    BLANK()
)
```

---

## 5. Dedicated Calendar Table (DAX Calculated Table)

Use **Modeling -> New table** in Power BI Desktop:

```dax
Calendar =
ADDCOLUMNS(
    CALENDAR(
        MIN( ecommerce_sales[Order Date] ),
        MAX( ecommerce_sales[Order Date] )
    ),
    "Year", YEAR( [Date] ),
    "Quarter", "Q" & FORMAT( [Date], "Q" ),
    "Month Number", MONTH( [Date] ),
    "Month Name", FORMAT( [Date], "MMM" ),
    "Year-Month", FORMAT( [Date], "YYYY-MM" )
)
```
