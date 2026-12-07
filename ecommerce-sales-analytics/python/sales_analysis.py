"""Exploratory Data Analysis & KPI Computation for E-Commerce Sales.

Loads the cleaned e-commerce dataset (`data/processed/ecommerce_sales_cleaned.csv`),
calculates executive KPIs, time-series trends, YoY/MoM growth, category/product/
regional breakdowns, customer retention metrics, and discount-profit correlations
using Pandas and NumPy, and saves structured outputs to JSON and Excel.
"""

from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import pandas as pd


def load_cleaned_data(clean_csv: Path) -> pd.DataFrame:
    """Load cleaned CSV dataset with proper datetime and numeric dtypes."""
    df = pd.read_csv(clean_csv, parse_dates=["Order Date"])
    return df


def compute_all_metrics(df: pd.DataFrame) -> tuple[dict[str, object], dict[str, pd.DataFrame]]:
    """Compute comprehensive EDA and business KPIs using Pandas and NumPy."""
    total_revenue = float(df["Sales"].sum())
    total_profit = float(df["Profit"].sum())
    total_orders = int(df["Order ID"].nunique())
    unique_customers = int(df["Customer ID"].nunique())
    total_units = int(df["Quantity"].sum())
    aov = float(total_revenue / total_orders)
    overall_margin = float((total_profit / total_revenue) * 100.0)

    # NumPy descriptive statistics on order-level sales & profit
    sales_arr = df["Sales"].to_numpy(dtype=float)
    profit_arr = df["Profit"].to_numpy(dtype=float)
    disc_arr = df["Discount"].to_numpy(dtype=float)
    margin_arr = df["Profit Margin (%)"].to_numpy(dtype=float)

    loss_orders = int((df["Profit"] < 0).sum())
    loss_order_pct = float((loss_orders / len(df)) * 100.0)
    corr_disc_margin = float(np.corrcoef(disc_arr, margin_arr)[0, 1])

    kpis = {
        "total_orders": total_orders,
        "unique_customers": unique_customers,
        "total_units_sold": total_units,
        "total_revenue": round(total_revenue, 2),
        "total_profit": round(total_profit, 2),
        "average_order_value": round(aov, 2),
        "median_order_value": round(float(np.median(sales_arr)), 2),
        "sales_std_dev": round(float(np.std(sales_arr, ddof=1)), 2),
        "overall_profit_margin_pct": round(overall_margin, 2),
        "median_profit_per_order": round(float(np.median(profit_arr)), 2),
        "avg_discount_pct": round(float(np.mean(disc_arr) * 100.0), 2),
        "loss_making_orders": loss_orders,
        "loss_making_orders_pct": round(loss_order_pct, 2),
        "discount_margin_correlation": round(corr_disc_margin, 4),
    }

    # 1. Yearly summary & YoY growth
    yearly_df = (
        df.groupby("Order Year", as_index=False)
        .agg(
            Total_Orders=("Order ID", "nunique"),
            Unique_Customers=("Customer ID", "nunique"),
            Total_Units=("Quantity", "sum"),
            Total_Revenue=("Sales", "sum"),
            Total_Profit=("Profit", "sum"),
        )
        .sort_values("Order Year")
    )
    yearly_df["AOV"] = (yearly_df["Total_Revenue"] / yearly_df["Total_Orders"]).round(2)
    yearly_df["Profit_Margin_Pct"] = ((yearly_df["Total_Profit"] / yearly_df["Total_Revenue"]) * 100.0).round(2)
    yearly_df["YoY_Revenue_Growth_Pct"] = (yearly_df["Total_Revenue"].pct_change() * 100.0).round(2)
    yearly_df["YoY_Profit_Growth_Pct"] = (yearly_df["Total_Profit"].pct_change() * 100.0).round(2)
    yearly_df["Total_Revenue"] = yearly_df["Total_Revenue"].round(2)
    yearly_df["Total_Profit"] = yearly_df["Total_Profit"].round(2)

    # 2. Monthly trend
    monthly_df = (
        df.groupby(["Year-Month", "Order Year", "Order Month"], as_index=False)
        .agg(
            Total_Orders=("Order ID", "nunique"),
            Total_Revenue=("Sales", "sum"),
            Total_Profit=("Profit", "sum"),
        )
        .sort_values("Year-Month")
    )
    monthly_df["Profit_Margin_Pct"] = ((monthly_df["Total_Profit"] / monthly_df["Total_Revenue"]) * 100.0).round(2)
    monthly_df["MoM_Revenue_Growth_Pct"] = (monthly_df["Total_Revenue"].pct_change() * 100.0).round(2)
    monthly_df["Total_Revenue"] = monthly_df["Total_Revenue"].round(2)
    monthly_df["Total_Profit"] = monthly_df["Total_Profit"].round(2)

    # Seasonality by calendar month (aggregated across all years)
    seasonality_df = (
        df.groupby(["Order Month", "Order Month Name"], as_index=False)
        .agg(
            Total_Orders=("Order ID", "nunique"),
            Total_Revenue=("Sales", "sum"),
            Total_Profit=("Profit", "sum"),
        )
        .sort_values("Order Month")
    )
    seasonality_df["Total_Revenue"] = seasonality_df["Total_Revenue"].round(2)
    seasonality_df["Total_Profit"] = seasonality_df["Total_Profit"].round(2)

    # 3. Category & Subcategory performance
    category_df = (
        df.groupby("Category", as_index=False)
        .agg(
            Total_Orders=("Order ID", "nunique"),
            Total_Units=("Quantity", "sum"),
            Total_Revenue=("Sales", "sum"),
            Total_Profit=("Profit", "sum"),
            Avg_Discount_Pct=("Discount", lambda s: round(float(s.mean() * 100.0), 2)),
        )
        .sort_values("Total_Revenue", ascending=False)
    )
    category_df["Profit_Margin_Pct"] = ((category_df["Total_Profit"] / category_df["Total_Revenue"]) * 100.0).round(2)
    category_df["Revenue_Share_Pct"] = ((category_df["Total_Revenue"] / total_revenue) * 100.0).round(2)
    category_df["Profit_Share_Pct"] = ((category_df["Total_Profit"] / total_profit) * 100.0).round(2)
    category_df["Total_Revenue"] = category_df["Total_Revenue"].round(2)
    category_df["Total_Profit"] = category_df["Total_Profit"].round(2)

    subcategory_df = (
        df.groupby(["Category", "Subcategory"], as_index=False)
        .agg(
            Total_Orders=("Order ID", "nunique"),
            Total_Revenue=("Sales", "sum"),
            Total_Profit=("Profit", "sum"),
        )
        .sort_values("Total_Profit", ascending=False)
    )
    subcategory_df["Profit_Margin_Pct"] = ((subcategory_df["Total_Profit"] / subcategory_df["Total_Revenue"]) * 100.0).round(2)
    subcategory_df["Total_Revenue"] = subcategory_df["Total_Revenue"].round(2)
    subcategory_df["Total_Profit"] = subcategory_df["Total_Profit"].round(2)

    # 4. Top 10 products by revenue
    product_df = (
        df.groupby(["Product Name", "Category", "Subcategory"], as_index=False)
        .agg(
            Total_Orders=("Order ID", "nunique"),
            Total_Units=("Quantity", "sum"),
            Total_Revenue=("Sales", "sum"),
            Total_Profit=("Profit", "sum"),
        )
        .sort_values("Total_Revenue", ascending=False)
    )
    product_df["Profit_Margin_Pct"] = ((product_df["Total_Profit"] / product_df["Total_Revenue"]) * 100.0).round(2)
    product_df["Total_Revenue"] = product_df["Total_Revenue"].round(2)
    product_df["Total_Profit"] = product_df["Total_Profit"].round(2)
    top10_products_df = product_df.head(10).reset_index(drop=True)

    # 5. Regional performance
    region_df = (
        df.groupby("Region", as_index=False)
        .agg(
            Total_Orders=("Order ID", "nunique"),
            Unique_Customers=("Customer ID", "nunique"),
            Total_Revenue=("Sales", "sum"),
            Total_Profit=("Profit", "sum"),
            Avg_Discount_Pct=("Discount", lambda s: round(float(s.mean() * 100.0), 2)),
        )
        .sort_values("Total_Revenue", ascending=False)
    )
    region_df["AOV"] = (region_df["Total_Revenue"] / region_df["Total_Orders"]).round(2)
    region_df["Profit_Margin_Pct"] = ((region_df["Total_Profit"] / region_df["Total_Revenue"]) * 100.0).round(2)
    region_df["Revenue_Share_Pct"] = ((region_df["Total_Revenue"] / total_revenue) * 100.0).round(2)
    region_df["Total_Revenue"] = region_df["Total_Revenue"].round(2)
    region_df["Total_Profit"] = region_df["Total_Profit"].round(2)

    # 6. Customer segmentation
    segment_df = (
        df.groupby("Segment", as_index=False)
        .agg(
            Unique_Customers=("Customer ID", "nunique"),
            Total_Orders=("Order ID", "nunique"),
            Total_Revenue=("Sales", "sum"),
            Total_Profit=("Profit", "sum"),
        )
        .sort_values("Total_Revenue", ascending=False)
    )
    segment_df["AOV"] = (segment_df["Total_Revenue"] / segment_df["Total_Orders"]).round(2)
    segment_df["Revenue_Per_Customer"] = (segment_df["Total_Revenue"] / segment_df["Unique_Customers"]).round(2)
    segment_df["Profit_Margin_Pct"] = ((segment_df["Total_Profit"] / segment_df["Total_Revenue"]) * 100.0).round(2)
    segment_df["Revenue_Share_Pct"] = ((segment_df["Total_Revenue"] / total_revenue) * 100.0).round(2)
    segment_df["Total_Revenue"] = segment_df["Total_Revenue"].round(2)
    segment_df["Total_Profit"] = segment_df["Total_Profit"].round(2)

    # 7. Repeat customer analysis
    cust_agg = df.groupby("Customer ID", as_index=False).agg(
        Order_Count=("Order ID", "nunique"),
        Customer_LTV=("Sales", "sum"),
        Customer_Profit=("Profit", "sum"),
    )
    cust_agg["Customer_Tier"] = np.where(
        cust_agg["Order_Count"] == 1,
        "One-Time Customer",
        np.where(cust_agg["Order_Count"] <= 4, "Repeat (2-4 Orders)", "Loyal (5+ Orders)"),
    )
    retention_df = (
        cust_agg.groupby("Customer_Tier", as_index=False)
        .agg(
            Customer_Count=("Customer ID", "count"),
            Total_Orders=("Order_Count", "sum"),
            Total_Revenue=("Customer_LTV", "sum"),
            Total_Profit=("Customer_Profit", "sum"),
            Avg_Customer_LTV=("Customer_LTV", "mean"),
        )
        .sort_values("Total_Revenue", ascending=False)
    )
    retention_df["Customer_Share_Pct"] = ((retention_df["Customer_Count"] / unique_customers) * 100.0).round(2)
    retention_df["Revenue_Share_Pct"] = ((retention_df["Total_Revenue"] / total_revenue) * 100.0).round(2)
    retention_df["Total_Revenue"] = retention_df["Total_Revenue"].round(2)
    retention_df["Total_Profit"] = retention_df["Total_Profit"].round(2)
    retention_df["Avg_Customer_LTV"] = retention_df["Avg_Customer_LTV"].round(2)

    repeat_cust_count = int((cust_agg["Order_Count"] > 1).sum())
    repeat_cust_pct = round((repeat_cust_count / unique_customers) * 100.0, 2)
    repeat_rev_pct = round((float(cust_agg.loc[cust_agg["Order_Count"] > 1, "Customer_LTV"].sum()) / total_revenue) * 100.0, 2)

    # 8. Discount band impact on profitability
    df_disc = df.copy()
    df_disc["Discount_Band"] = pd.cut(
        df_disc["Discount"],
        bins=[-0.001, 0.0, 0.10, 0.20, 0.30, 1.0],
        labels=["No Discount (0%)", "Low (1%-10%)", "Moderate (11%-20%)", "High (21%-30%)", "Heavy (>30%)"],
    )
    discount_df = (
        df_disc.groupby("Discount_Band", observed=False, as_index=False)
        .agg(
            Order_Count=("Order ID", "nunique"),
            Total_Revenue=("Sales", "sum"),
            Total_Profit=("Profit", "sum"),
            Loss_Making_Orders=("Profit", lambda s: int((s < 0).sum())),
        )
    )
    discount_df["Profit_Margin_Pct"] = ((discount_df["Total_Profit"] / discount_df["Total_Revenue"]) * 100.0).round(2)
    discount_df["Loss_Rate_Pct"] = ((discount_df["Loss_Making_Orders"] / discount_df["Order_Count"]) * 100.0).round(2)
    discount_df["Total_Revenue"] = discount_df["Total_Revenue"].round(2)
    discount_df["Total_Profit"] = discount_df["Total_Profit"].round(2)

    # 9. Payment method breakdown
    payment_df = (
        df.groupby("Payment Method", as_index=False)
        .agg(
            Total_Orders=("Order ID", "nunique"),
            Total_Revenue=("Sales", "sum"),
            Total_Profit=("Profit", "sum"),
        )
        .sort_values("Total_Revenue", ascending=False)
    )
    payment_df["AOV"] = (payment_df["Total_Revenue"] / payment_df["Total_Orders"]).round(2)
    payment_df["Order_Share_Pct"] = ((payment_df["Total_Orders"] / total_orders) * 100.0).round(2)
    payment_df["Total_Revenue"] = payment_df["Total_Revenue"].round(2)
    payment_df["Total_Profit"] = payment_df["Total_Profit"].round(2)

    metrics = {
        "kpis": kpis,
        "repeat_customer_summary": {
            "repeat_customers": repeat_cust_count,
            "repeat_customer_rate_pct": repeat_cust_pct,
            "repeat_revenue_share_pct": repeat_rev_pct,
        },
        "yearly": yearly_df.to_dict(orient="records"),
        "monthly": monthly_df.to_dict(orient="records"),
        "seasonality": seasonality_df.to_dict(orient="records"),
        "category": category_df.to_dict(orient="records"),
        "subcategory": subcategory_df.to_dict(orient="records"),
        "top10_products": top10_products_df.to_dict(orient="records"),
        "region": region_df.to_dict(orient="records"),
        "segment": segment_df.to_dict(orient="records"),
        "retention": retention_df.to_dict(orient="records"),
        "discount_bands": discount_df.astype({"Discount_Band": str}).to_dict(orient="records"),
        "payment_methods": payment_df.to_dict(orient="records"),
    }

    tables = {
        "Executive_Yearly": yearly_df,
        "Monthly_Trend": monthly_df,
        "Category_Performance": category_df,
        "Subcategory_Performance": subcategory_df,
        "Top10_Products": top10_products_df,
        "Regional_Performance": region_df,
        "Customer_Segments": segment_df,
        "Customer_Retention": retention_df,
        "Discount_Impact": discount_df,
        "Payment_Methods": payment_df,
    }
    return metrics, tables


def save_analysis_outputs(
    metrics: dict[str, object],
    tables: dict[str, pd.DataFrame],
    json_path: Path,
    excel_path: Path,
) -> None:
    """Persist computed metrics to JSON and multi-sheet Excel workbook."""
    json_path.parent.mkdir(parents=True, exist_ok=True)
    excel_path.parent.mkdir(parents=True, exist_ok=True)

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2)

    with pd.ExcelWriter(excel_path, engine="openpyxl") as writer:
        kpi_df = pd.DataFrame(list(metrics["kpis"].items()), columns=["Metric", "Value"])
        kpi_df.to_excel(writer, sheet_name="Executive_KPIs", index=False)
        for sheet_name, tbl in tables.items():
            tbl.to_excel(writer, sheet_name=sheet_name[:31], index=False)


if __name__ == "__main__":
    project_root = Path(__file__).resolve().parent.parent
    clean_csv_path = project_root / "data" / "processed" / "ecommerce_sales_cleaned.csv"
    metrics_json_path = project_root / "data" / "processed" / "analysis_metrics.json"
    summary_xlsx_path = project_root / "reports" / "ecommerce_analysis_summary.xlsx"

    cleaned_df = load_cleaned_data(clean_csv_path)
    computed_metrics, computed_tables = compute_all_metrics(cleaned_df)
    save_analysis_outputs(computed_metrics, computed_tables, metrics_json_path, summary_xlsx_path)

    k = computed_metrics["kpis"]
    print("=== E-COMMERCE SALES EXECUTIVE KPIs ===")
    print(f"Total Orders       : {k['total_orders']:,}")
    print(f"Unique Customers   : {k['unique_customers']:,}")
    print(f"Total Revenue      : ${k['total_revenue']:,.2f}")
    print(f"Total Profit       : ${k['total_profit']:,.2f}")
    print(f"Average Order Value: ${k['average_order_value']:,.2f}")
    print(f"Profit Margin      : {k['overall_profit_margin_pct']:.2f}%")
    print(f"Saved JSON metrics : {metrics_json_path}")
    print(f"Saved Excel report : {summary_xlsx_path}")
