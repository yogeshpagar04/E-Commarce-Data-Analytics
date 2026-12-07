"""Export cleaned e-commerce data into a compact lookup-encoded JSON for the web BI dashboard."""

from __future__ import annotations

import json
from pathlib import Path
import pandas as pd


def export_dashboard_json(clean_csv: Path, out_json: Path) -> dict[str, object]:
    df = pd.read_csv(clean_csv)

    categories = sorted(df["Category"].unique().tolist())
    subcategories = sorted(df["Subcategory"].unique().tolist())
    products = sorted(df["Product Name"].unique().tolist())
    regions = ["West", "Central", "East", "South"]
    segments = ["Corporate", "Consumer", "Home Office"]
    payments = sorted(df["Payment Method"].unique().tolist())
    customers = sorted(df["Customer ID"].unique().tolist())

    cat_map = {v: i for i, v in enumerate(categories)}
    sub_map = {v: i for i, v in enumerate(subcategories)}
    prod_map = {v: i for i, v in enumerate(products)}
    reg_map = {v: i for i, v in enumerate(regions)}
    seg_map = {v: i for i, v in enumerate(segments)}
    pay_map = {v: i for i, v in enumerate(payments)}
    cust_map = {v: i for i, v in enumerate(customers)}

    # Compact row format:
    # [OrderDate, YearMonth, CatIdx, SubcatIdx, ProdIdx, RegIdx, SegIdx, PayIdx, CustIdx, Sales, Profit, Qty, Discount]
    rows = [
        [
            r["Order Date"],
            r["Year-Month"],
            cat_map[r["Category"]],
            sub_map[r["Subcategory"]],
            prod_map[r["Product Name"]],
            reg_map[r["Region"]],
            seg_map[r["Segment"]],
            pay_map[r["Payment Method"]],
            cust_map[r["Customer ID"]],
            round(float(r["Sales"]), 2),
            round(float(r["Profit"]), 2),
            int(r["Quantity"]),
            round(float(r["Discount"]), 2),
        ]
        for _, r in df.iterrows()
    ]

    payload = {
        "meta": {
            "is_synthetic": True,
            "total_records": len(rows),
            "min_date": str(df["Order Date"].min()),
            "max_date": str(df["Order Date"].max()),
        },
        "lookups": {
            "categories": categories,
            "subcategories": subcategories,
            "products": products,
            "regions": regions,
            "segments": segments,
            "payments": payments,
        },
        "rows": rows,
    }

    out_json.parent.mkdir(parents=True, exist_ok=True)
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(payload, f, separators=(",", ":"))
    return payload


if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent
    clean_csv = root / "data" / "processed" / "ecommerce_sales_cleaned.csv"
    out_json = root / "dashboard" / "dashboard_data.json"
    data = export_dashboard_json(clean_csv, out_json)
    size_kb = out_json.stat().st_size / 1024.0
    print(f"Exported {len(data['rows']):,} rows to {out_json} ({size_kb:.1f} KB)")
