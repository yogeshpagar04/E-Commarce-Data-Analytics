"""Data Cleaning & Validation Pipeline for E-Commerce Sales Analytics.

Reads the raw synthetic dataset (`data/raw/synthetic_ecommerce_sales_raw.csv`),
performs systematic cleaning, type normalization, missing-value handling,
deduplication, business-rule validation, and IQR outlier detection, then exports
clean CSV and Excel outputs plus an audit JSON summary.
"""

from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import pandas as pd

from generate_dataset import generate_synthetic_dataset


CATEGORY_TITLE_MAP = {
    "technology": "Technology",
    "furniture": "Furniture",
    "office supplies": "Office Supplies",
}


def load_raw_data(raw_path: Path) -> pd.DataFrame:
    """Load raw CSV data, generating the synthetic dataset if not yet present."""
    if not raw_path.exists():
        print(f"Raw dataset not found at {raw_path}. Generating synthetic dataset...")
        generate_synthetic_dataset(raw_path)
    return pd.read_csv(raw_path, dtype={"Order ID": str, "Customer ID": str})


def clean_ecommerce_data(raw_path: Path, processed_dir: Path) -> tuple[pd.DataFrame, dict]:
    """Execute end-to-end cleaning pipeline and return cleaned DataFrame + audit metrics."""
    df = load_raw_data(raw_path).copy()
    audit: dict[str, object] = {
        "raw_rows": int(len(df)),
        "raw_columns": int(df.shape[1]),
        "missing_before": {col: int(v) for col, v in df.isna().sum().items() if v > 0},
    }

    # 1. Remove exact duplicate rows and duplicate Order IDs
    exact_dups = int(df.duplicated().sum())
    df = df.drop_duplicates().reset_index(drop=True)
    order_id_dups = int(df.duplicated(subset=["Order ID"]).sum())
    df = df.drop_duplicates(subset=["Order ID"], keep="first").reset_index(drop=True)
    audit["exact_duplicates_removed"] = exact_dups
    audit["order_id_duplicates_removed"] = order_id_dups

    # 2. Standardize string columns (trim whitespace, normalize casing)
    text_cols = ["Order ID", "Customer ID", "Product Name", "Category", "Subcategory", "Region", "Segment", "Payment Method"]
    for col in text_cols:
        mask = df[col].notna()
        df.loc[mask, col] = df.loc[mask, col].astype(str).str.strip()

    df["Category"] = (
        df["Category"]
        .str.lower()
        .map(CATEGORY_TITLE_MAP)
        .fillna(df["Category"])
    )

    # 3. Fix incorrect data types (strip currency symbols from Sales, coerce numerics)
    df["Sales"] = (
        df["Sales"]
        .astype(str)
        .str.replace("$", "", regex=False)
        .str.replace(",", "", regex=False)
        .replace({"nan": np.nan, "None": np.nan, "": np.nan})
    )
    for num_col in ["Sales", "Quantity", "Discount", "Profit"]:
        df[num_col] = pd.to_numeric(df[num_col], errors="coerce")

    # 4. Convert Order Date across mixed date formats
    df["Order Date"] = pd.to_datetime(df["Order Date"], format="mixed", errors="coerce")
    invalid_dates = int(df["Order Date"].isna().sum())
    audit["invalid_dates_dropped"] = invalid_dates

    # 5. Handle missing values
    # Drop rows missing critical identifiers, dates, or Sales
    critical_cols = ["Order ID", "Order Date", "Customer ID", "Sales"]
    before_critical = len(df)
    df = df.dropna(subset=critical_cols).reset_index(drop=True)
    audit["rows_dropped_missing_critical"] = int(before_critical - len(df))

    # Impute non-critical missing fields transparently
    missing_discount_count = int(df["Discount"].isna().sum())
    df["Discount"] = df["Discount"].fillna(0.0)

    missing_region_count = int(df["Region"].isna().sum())
    region_mode = df["Region"].mode()[0]
    df["Region"] = df["Region"].fillna(region_mode)

    missing_payment_count = int(df["Payment Method"].isna().sum())
    payment_mode = df["Payment Method"].mode()[0]
    df["Payment Method"] = df["Payment Method"].fillna(payment_mode)

    # Impute missing Profit using the corresponding Category's median profit margin
    missing_profit_count = int(df["Profit"].isna().sum())
    valid_margin_rows = df["Profit"].notna() & (df["Sales"] > 0)
    category_median_margin = (
        (df.loc[valid_margin_rows, "Profit"] / df.loc[valid_margin_rows, "Sales"])
        .groupby(df.loc[valid_margin_rows, "Category"])
        .median()
        .to_dict()
    )
    profit_na_mask = df["Profit"].isna()
    df.loc[profit_na_mask, "Profit"] = (
        df.loc[profit_na_mask, "Sales"]
        * df.loc[profit_na_mask, "Category"].map(category_median_margin)
    ).round(2)

    audit["imputed_values"] = {
        "Discount_filled_zero": missing_discount_count,
        f"Region_filled_mode ({region_mode})": missing_region_count,
        f"Payment Method_filled_mode ({payment_mode})": missing_payment_count,
        "Profit_filled_category_median_margin": missing_profit_count,
    }

    # 6. Validate Sales, Quantity, and Discount business rules
    invalid_qty = int((df["Quantity"] <= 0).sum())
    invalid_sales = int((df["Sales"] <= 0).sum())
    invalid_discount = int(((df["Discount"] < 0) | (df["Discount"] > 0.80)).sum())

    valid_mask = (
        (df["Quantity"] > 0)
        & (df["Sales"] > 0)
        & (df["Discount"] >= 0)
        & (df["Discount"] <= 0.80)
    )
    df = df.loc[valid_mask].reset_index(drop=True)
    df["Quantity"] = df["Quantity"].astype(int)
    df["Is Synthetic"] = df["Is Synthetic"].astype(bool)

    audit["invalid_business_rules_removed"] = {
        "non_positive_quantity": invalid_qty,
        "non_positive_sales": invalid_sales,
        "out_of_range_discount": invalid_discount,
        "total_invalid_rows_removed": int((~valid_mask).sum()),
    }

    # 7. Detect outliers using dual-level IQR analysis:
    #    - Order-level Category IQR (Q3 + 1.5*IQR): flags legitimate high-value bulk orders (`Is Outlier`)
    #    - Product-level Unit-Price IQR (Q3 + 3.0*IQR): isolates true pricing/data-entry anomalies for removal
    df["_unit_price_est"] = df["Sales"] / df["Quantity"]
    outlier_bounds: dict[str, dict[str, float]] = {}
    mild_outlier_flags = pd.Series(False, index=df.index)

    for cat, group in df.groupby("Category"):
        q1 = float(group["Sales"].quantile(0.25))
        q3 = float(group["Sales"].quantile(0.75))
        iqr = q3 - q1
        upper_mild = q3 + 1.5 * iqr
        outlier_bounds[str(cat)] = {
            "Q1": round(q1, 2),
            "Q3": round(q3, 2),
            "IQR": round(iqr, 2),
            "Upper_Mild_1.5x": round(upper_mild, 2),
        }
        cat_mask = df["Category"] == cat
        mild_outlier_flags = mild_outlier_flags | (cat_mask & (df["Sales"] > upper_mild))

    extreme_outlier_flags = pd.Series(False, index=df.index)
    for prod, group in df.groupby("Product Name"):
        uq1 = float(group["_unit_price_est"].quantile(0.25))
        uq3 = float(group["_unit_price_est"].quantile(0.75))
        uiqr = max(uq3 - uq1, 0.25 * uq3)
        unit_upper_extreme = uq3 + 3.0 * uiqr
        prod_mask = df["Product Name"] == prod
        extreme_outlier_flags = extreme_outlier_flags | (prod_mask & (df["_unit_price_est"] > unit_upper_extreme))

    df["Is Outlier"] = mild_outlier_flags
    extreme_df = df.loc[extreme_outlier_flags].drop(columns=["_unit_price_est"]).copy()
    df = df.loc[~extreme_outlier_flags].drop(columns=["_unit_price_est"]).reset_index(drop=True)

    # Recompute mild outlier flag on clean dataframe for reference
    audit["iqr_bounds_by_category"] = outlier_bounds
    audit["extreme_outliers_removed"] = int(len(extreme_df))
    audit["mild_high_value_outliers_flagged"] = int(df["Is Outlier"].sum())

    # 8. Feature engineering for EDA, SQL, and Power BI
    df["Profit Margin (%)"] = np.round((df["Profit"] / df["Sales"]) * 100.0, 2)
    df["Order Year"] = df["Order Date"].dt.year
    df["Order Month"] = df["Order Date"].dt.month
    df["Order Month Name"] = df["Order Date"].dt.strftime("%b")
    df["Order Quarter"] = "Q" + df["Order Date"].dt.quarter.astype(str)
    df["Year-Month"] = df["Order Date"].dt.strftime("%Y-%m")

    # Sort chronologically by Order Date and Order ID
    df = df.sort_values(["Order Date", "Order ID"]).reset_index(drop=True)

    audit["clean_rows"] = int(len(df))
    audit["clean_columns"] = int(df.shape[1])
    audit["missing_after"] = int(df.isna().sum().sum())
    audit["date_range"] = {
        "min_date": df["Order Date"].min().strftime("%Y-%m-%d"),
        "max_date": df["Order Date"].max().strftime("%Y-%m-%d"),
    }

    # 9. Export cleaned datasets and audit report
    processed_dir.mkdir(parents=True, exist_ok=True)
    clean_csv = processed_dir / "ecommerce_sales_cleaned.csv"
    clean_xlsx = processed_dir / "ecommerce_sales_cleaned.xlsx"
    outliers_csv = processed_dir / "extreme_outliers_removed.csv"
    summary_json = processed_dir / "cleaning_summary.json"

    df_export = df.copy()
    df_export["Order Date"] = df_export["Order Date"].dt.strftime("%Y-%m-%d")
    df_export.to_csv(clean_csv, index=False)
    df_export.to_excel(clean_xlsx, index=False, sheet_name="Cleaned_Sales")

    if not extreme_df.empty:
        extreme_export = extreme_df.copy()
        extreme_export["Order Date"] = extreme_export["Order Date"].dt.strftime("%Y-%m-%d")
        extreme_export.to_csv(outliers_csv, index=False)

    with open(summary_json, "w", encoding="utf-8") as f:
        json.dump(audit, f, indent=2)

    return df, audit


if __name__ == "__main__":
    project_root = Path(__file__).resolve().parent.parent
    raw_file = project_root / "data" / "raw" / "synthetic_ecommerce_sales_raw.csv"
    processed_folder = project_root / "data" / "processed"

    cleaned_df, summary = clean_ecommerce_data(raw_file, processed_folder)
    print("=== DATA CLEANING SUMMARY ===")
    print(f"Raw records          : {summary['raw_rows']:,}")
    print(f"Exact dups removed   : {summary['exact_duplicates_removed']:,}")
    print(f"Order ID dups removed: {summary['order_id_duplicates_removed']:,}")
    print(f"Missing critical drop: {summary['rows_dropped_missing_critical']:,}")
    print(f"Invalid rules drop   : {summary['invalid_business_rules_removed']['total_invalid_rows_removed']:,}")
    print(f"Extreme outliers drop: {summary['extreme_outliers_removed']:,}")
    print(f"Clean records saved  : {summary['clean_rows']:,}")
    print(f"Remaining nulls      : {summary['missing_after']}")
    print(f"Date range           : {summary['date_range']['min_date']} to {summary['date_range']['max_date']}")
