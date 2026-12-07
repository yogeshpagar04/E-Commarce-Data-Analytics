"""Publication-Ready Visualization Suite using Matplotlib and Seaborn.

Generates five core analytical charts from the cleaned e-commerce dataset
and saves high-DPI PNG files into `reports/figures/`:
    1. 01_monthly_sales_trend.png
    2. 02_category_performance.png
    3. 03_regional_revenue.png
    4. 04_profit_distribution.png
    5. 05_customer_segmentation.png
"""

from __future__ import annotations

from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import numpy as np
import pandas as pd
import seaborn as sns


PALETTE = {
    "navy": "#1B365D",
    "teal": "#008080",
    "amber": "#D97706",
    "coral": "#DC2626",
    "slate": "#475569",
    "light_bg": "#F8FAFC",
}


def configure_style() -> None:
    """Apply clean, modern BI chart styling."""
    sns.set_theme(style="whitegrid", context="notebook")
    plt.rcParams.update(
        {
            "figure.facecolor": "white",
            "axes.facecolor": "white",
            "axes.edgecolor": "#CBD5E1",
            "axes.titleweight": "bold",
            "axes.titlesize": 13,
            "axes.labelsize": 11,
            "grid.color": "#E2E8F0",
            "grid.linestyle": "--",
            "grid.alpha": 0.7,
            "font.family": "sans-serif",
        }
    )


def plot_monthly_sales_trend(df: pd.DataFrame, out_dir: Path) -> Path:
    """Chart 1: Monthly Revenue & Profit Trend (2023-2025)."""
    monthly = (
        df.groupby("Year-Month", as_index=False)
        .agg(Revenue=("Sales", "sum"), Profit=("Profit", "sum"), Orders=("Order ID", "nunique"))
        .sort_values("Year-Month")
    )

    fig, ax = plt.subplots(figsize=(13, 5.8))
    x = np.arange(len(monthly))

    ax.plot(x, monthly["Revenue"] / 1_000, marker="o", linewidth=2.4, markersize=5, color=PALETTE["navy"], label="Monthly Revenue ($K)")
    ax.fill_between(x, monthly["Revenue"] / 1_000, alpha=0.10, color=PALETTE["navy"])
    ax.plot(x, monthly["Profit"] / 1_000, marker="s", linewidth=2.0, markersize=4.5, color=PALETTE["teal"], label="Monthly Profit ($K)")

    # Annotate peak revenue month
    peak_idx = int(monthly["Revenue"].idxmax())
    peak_row = monthly.loc[peak_idx]
    ax.annotate(
        f"Peak: {peak_row['Year-Month']}\n${peak_row['Revenue']:,.0f}",
        xy=(peak_idx, peak_row["Revenue"] / 1_000),
        xytext=(max(0, peak_idx - 5), peak_row["Revenue"] / 1_000 + 35),
        arrowprops={"arrowstyle": "->", "color": PALETTE["coral"], "lw": 1.4},
        fontsize=9.5,
        fontweight="bold",
        color=PALETTE["coral"],
        bbox={"boxstyle": "round,pad=0.3", "fc": "#FFF5F5", "ec": PALETTE["coral"], "alpha": 0.9},
    )

    tick_idx = x[::3]
    ax.set_xticks(tick_idx)
    ax.set_xticklabels(monthly["Year-Month"].iloc[tick_idx], rotation=35, ha="right")
    ax.yaxis.set_major_formatter(mtick.FormatStrFormatter("$%dK"))
    ax.set_title("Monthly Revenue & Profit Trend (2023 - 2025) [Synthetic Data]", pad=14)
    ax.set_xlabel("Order Month (YYYY-MM)")
    ax.set_ylabel("Amount ($ Thousands)")
    ax.legend(frameon=True, loc="upper left")
    sns.despine()
    plt.tight_layout()

    out_path = out_dir / "01_monthly_sales_trend.png"
    fig.savefig(out_path, dpi=220)
    plt.close(fig)
    return out_path


def plot_category_performance(df: pd.DataFrame, out_dir: Path) -> Path:
    """Chart 2: Category Revenue/Profit Comparison & Subcategory Profit Margin."""
    cat_df = (
        df.groupby("Category", as_index=False)
        .agg(Revenue=("Sales", "sum"), Profit=("Profit", "sum"))
        .sort_values("Revenue", ascending=False)
    )
    cat_df["Margin"] = (cat_df["Profit"] / cat_df["Revenue"]) * 100.0

    sub_df = (
        df.groupby("Subcategory", as_index=False)
        .agg(Revenue=("Sales", "sum"), Profit=("Profit", "sum"))
        .sort_values("Profit", ascending=True)
    )
    sub_df["Margin"] = (sub_df["Profit"] / sub_df["Revenue"]) * 100.0

    fig, axes = plt.subplots(1, 2, figsize=(14, 5.8))

    # Left: Category Revenue vs Profit
    y_pos = np.arange(len(cat_df))
    bar_h = 0.35
    b1 = axes[0].barh(y_pos - bar_h / 2, cat_df["Revenue"] / 1e6, height=bar_h, color=PALETTE["navy"], label="Revenue ($M)")
    b2 = axes[0].barh(y_pos + bar_h / 2, cat_df["Profit"] / 1e6, height=bar_h, color=PALETTE["teal"], label="Profit ($M)")
    axes[0].set_yticks(y_pos)
    axes[0].set_yticklabels(cat_df["Category"])
    axes[0].invert_yaxis()
    axes[0].xaxis.set_major_formatter(mtick.FormatStrFormatter("$%.1fM"))
    axes[0].set_title("Revenue & Profit by Category")
    axes[0].set_xlabel("USD ($ Millions)")
    axes[0].legend(loc="lower right")

    for rect, margin in zip(b1, cat_df["Margin"]):
        w = rect.get_width()
        axes[0].text(w + 0.04, rect.get_y() + rect.get_height() / 2, f"${w:.2f}M", va="center", fontsize=9)
    for rect, margin in zip(b2, cat_df["Margin"]):
        w = rect.get_width()
        axes[0].text(w + 0.04, rect.get_y() + rect.get_height() / 2, f"${w:.2f}M ({margin:.1f}%)", va="center", fontsize=9, color=PALETTE["teal"])
    axes[0].set_xlim(0, float(cat_df["Revenue"].max() / 1e6) * 1.25)

    # Right: Subcategory Profit Margin %
    colors = [PALETTE["teal"] if m >= 20 else PALETTE["amber"] for m in sub_df["Margin"]]
    bars = axes[1].barh(sub_df["Subcategory"], sub_df["Margin"], color=colors)
    axes[1].set_title("Profit Margin (%) by Subcategory")
    axes[1].set_xlabel("Profit Margin (%)")
    axes[1].xaxis.set_major_formatter(mtick.PercentFormatter())
    for rect in bars:
        w = rect.get_width()
        axes[1].text(w + 0.4, rect.get_y() + rect.get_height() / 2, f"{w:.1f}%", va="center", fontsize=9)
    axes[1].set_xlim(0, float(sub_df["Margin"].max()) * 1.18)

    fig.suptitle("Product Category & Subcategory Performance [Synthetic Data]", fontsize=14, fontweight="bold", y=1.02)
    sns.despine()
    plt.tight_layout()

    out_path = out_dir / "02_category_performance.png"
    fig.savefig(out_path, dpi=220, bbox_inches="tight")
    plt.close(fig)
    return out_path


def plot_regional_revenue(df: pd.DataFrame, out_dir: Path) -> Path:
    """Chart 3: Regional Revenue, Profit, and Average Discount Comparison."""
    reg = (
        df.groupby("Region", as_index=False)
        .agg(
            Revenue=("Sales", "sum"),
            Profit=("Profit", "sum"),
            Orders=("Order ID", "nunique"),
            Avg_Discount=("Discount", lambda s: s.mean() * 100.0),
        )
        .sort_values("Revenue", ascending=False)
    )
    reg["Margin"] = (reg["Profit"] / reg["Revenue"]) * 100.0

    fig, ax1 = plt.subplots(figsize=(10.5, 5.6))
    x = np.arange(len(reg))
    width = 0.36

    bars_rev = ax1.bar(x - width / 2, reg["Revenue"] / 1e6, width, color=PALETTE["navy"], label="Revenue ($M)")
    bars_prof = ax1.bar(x + width / 2, reg["Profit"] / 1e6, width, color=PALETTE["teal"], label="Profit ($M)")

    ax1.set_xticks(x)
    ax1.set_xticklabels(reg["Region"], fontsize=11)
    ax1.yaxis.set_major_formatter(mtick.FormatStrFormatter("$%.1fM"))
    ax1.set_ylabel("USD ($ Millions)")
    ax1.set_ylim(0, float(reg["Revenue"].max() / 1e6) * 1.25)

    for rect in bars_rev:
        h = rect.get_height()
        ax1.text(rect.get_x() + rect.get_width() / 2, h + 0.04, f"${h:.2f}M", ha="center", va="bottom", fontsize=9)
    for rect in bars_prof:
        h = rect.get_height()
        ax1.text(rect.get_x() + rect.get_width() / 2, h + 0.04, f"${h:.2f}M", ha="center", va="bottom", fontsize=9)

    ax2 = ax1.twinx()
    ax2.plot(x, reg["Margin"], color=PALETTE["amber"], marker="D", linewidth=2.3, markersize=7, label="Profit Margin (%)")
    ax2.set_ylabel("Profit Margin (%)", color=PALETTE["amber"])
    ax2.yaxis.set_major_formatter(mtick.PercentFormatter())
    ax2.set_ylim(0, float(reg["Margin"].max()) * 1.48)
    for xi, m in zip(x, reg["Margin"]):
        ax2.text(
            xi,
            m + 0.85,
            f"{m:.1f}%",
            ha="center",
            va="bottom",
            fontsize=9.5,
            fontweight="bold",
            color=PALETTE["amber"],
            bbox={"boxstyle": "round,pad=0.18", "fc": "white", "ec": PALETTE["amber"], "alpha": 0.94},
        )

    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper right", frameon=True)
    ax1.set_title("Regional Revenue, Profit & Margin Performance [Synthetic Data]", pad=14)
    ax2.grid(False)
    sns.despine(right=False)
    plt.tight_layout()

    out_path = out_dir / "03_regional_revenue.png"
    fig.savefig(out_path, dpi=220)
    plt.close(fig)
    return out_path


def plot_profit_distribution(df: pd.DataFrame, out_dir: Path) -> Path:
    """Chart 4: Order Profit Distribution & Discount Band Margin Impact."""
    fig, axes = plt.subplots(1, 2, figsize=(14, 5.6))

    # Left: Profit distribution clipped to 1st-99th percentile for clear visibility
    p_low, p_high = df["Profit"].quantile([0.01, 0.99])
    clipped = df[(df["Profit"] >= p_low) & (df["Profit"] <= p_high)]
    sns.histplot(clipped["Profit"], bins=45, kde=True, color=PALETTE["navy"], ax=axes[0], edgecolor="white")
    axes[0].axvline(0, color=PALETTE["coral"], linestyle="--", linewidth=1.8, label="Break-Even ($0)")
    axes[0].axvline(df["Profit"].median(), color=PALETTE["teal"], linestyle="-.", linewidth=1.8, label=f"Median (${df['Profit'].median():.2f})")
    axes[0].set_title("Order Profit Distribution (1st-99th Percentile)")
    axes[0].set_xlabel("Order Profit ($)")
    axes[0].set_ylabel("Order Count")
    axes[0].legend()

    # Right: Profit Margin by Discount Band
    df_tmp = df.copy()
    df_tmp["Discount_Band"] = pd.cut(
        df_tmp["Discount"],
        bins=[-0.001, 0.0, 0.10, 0.20, 0.30, 1.0],
        labels=["0%", "1%-10%", "11%-20%", "21%-30%", ">30%"],
    )
    disc_agg = (
        df_tmp.groupby("Discount_Band", observed=False, as_index=False)
        .agg(Revenue=("Sales", "sum"), Profit=("Profit", "sum"))
    )
    disc_agg["Margin"] = (disc_agg["Profit"] / disc_agg["Revenue"]) * 100.0
    bar_colors = [PALETTE["teal"] if m > 10 else (PALETTE["amber"] if m > 0 else PALETTE["coral"]) for m in disc_agg["Margin"]]
    bars = axes[1].bar(disc_agg["Discount_Band"].astype(str), disc_agg["Margin"], color=bar_colors)
    axes[1].axhline(0, color="#334155", linewidth=1.2)
    axes[1].set_title("Profit Margin (%) by Discount Tier")
    axes[1].set_xlabel("Discount Band")
    axes[1].set_ylabel("Profit Margin (%)")
    axes[1].yaxis.set_major_formatter(mtick.PercentFormatter())

    for rect in bars:
        h = rect.get_height()
        offset = 0.6 if h >= 0 else -1.6
        axes[1].text(rect.get_x() + rect.get_width() / 2, h + offset, f"{h:.1f}%", ha="center", va="bottom" if h >= 0 else "top", fontsize=9.5, fontweight="bold")
    axes[1].set_ylim(min(-5, float(disc_agg["Margin"].min()) - 4), float(disc_agg["Margin"].max()) * 1.2)

    fig.suptitle("Profitability Distribution & Discount Erosion Analysis [Synthetic Data]", fontsize=14, fontweight="bold", y=1.02)
    sns.despine()
    plt.tight_layout()

    out_path = out_dir / "04_profit_distribution.png"
    fig.savefig(out_path, dpi=220, bbox_inches="tight")
    plt.close(fig)
    return out_path


def plot_customer_segmentation(df: pd.DataFrame, out_dir: Path) -> Path:
    """Chart 5: Customer Segment Revenue/AOV & Repeat Purchase Tier Breakdown."""
    seg = (
        df.groupby("Segment", as_index=False)
        .agg(Revenue=("Sales", "sum"), Profit=("Profit", "sum"), Orders=("Order ID", "nunique"))
        .sort_values("Revenue", ascending=False)
    )
    seg["AOV"] = seg["Revenue"] / seg["Orders"]

    cust_orders = df.groupby("Customer ID", as_index=False).agg(Orders=("Order ID", "nunique"), LTV=("Sales", "sum"))
    cust_orders["Tier"] = np.where(
        cust_orders["Orders"] == 1,
        "One-Time (1)",
        np.where(cust_orders["Orders"] <= 4, "Repeat (2-4)", "Loyal (5+)"),
    )
    tier_order = ["One-Time (1)", "Repeat (2-4)", "Loyal (5+)"]
    tier_df = (
        cust_orders.groupby("Tier", as_index=False)
        .agg(Customers=("Customer ID", "count"), Revenue=("LTV", "sum"))
        .set_index("Tier")
        .reindex(tier_order)
        .reset_index()
    )
    tier_df["Rev_Share"] = (tier_df["Revenue"] / tier_df["Revenue"].sum()) * 100.0

    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.5))

    # Left: Segment Revenue + AOV annotations
    bars1 = axes[0].bar(seg["Segment"], seg["Revenue"] / 1e6, color=[PALETTE["navy"], PALETTE["teal"], PALETTE["amber"]])
    axes[0].set_title("Revenue & Average Order Value by Segment")
    axes[0].set_ylabel("Total Revenue ($ Millions)")
    axes[0].yaxis.set_major_formatter(mtick.FormatStrFormatter("$%.1fM"))
    axes[0].set_ylim(0, float(seg["Revenue"].max() / 1e6) * 1.25)
    for rect, aov in zip(bars1, seg["AOV"]):
        h = rect.get_height()
        axes[0].text(rect.get_x() + rect.get_width() / 2, h + 0.05, f"${h:.2f}M\n(AOV: ${aov:,.0f})", ha="center", va="bottom", fontsize=9.5)

    # Right: Customer Retention Tier Revenue Share
    bars2 = axes[1].bar(tier_df["Tier"], tier_df["Rev_Share"], color=[PALETTE["slate"], PALETTE["teal"], PALETTE["navy"]])
    axes[1].set_title("Revenue Share (%) by Customer Purchase Frequency")
    axes[1].set_ylabel("Share of Total Revenue (%)")
    axes[1].yaxis.set_major_formatter(mtick.PercentFormatter())
    axes[1].set_ylim(0, float(tier_df["Rev_Share"].max()) * 1.25)
    for rect, cust_cnt in zip(bars2, tier_df["Customers"]):
        h = rect.get_height()
        axes[1].text(rect.get_x() + rect.get_width() / 2, h + 1.0, f"{h:.1f}%\n({cust_cnt:,} custs)", ha="center", va="bottom", fontsize=9.5)

    fig.suptitle("Customer Segmentation & Retention Analysis [Synthetic Data]", fontsize=14, fontweight="bold", y=1.02)
    sns.despine()
    plt.tight_layout()

    out_path = out_dir / "05_customer_segmentation.png"
    fig.savefig(out_path, dpi=220, bbox_inches="tight")
    plt.close(fig)
    return out_path


def generate_all_charts(clean_csv: Path, fig_dir: Path) -> list[Path]:
    """Generate and save all five analytical charts."""
    configure_style()
    fig_dir.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(clean_csv, parse_dates=["Order Date"])
    return [
        plot_monthly_sales_trend(df, fig_dir),
        plot_category_performance(df, fig_dir),
        plot_regional_revenue(df, fig_dir),
        plot_profit_distribution(df, fig_dir),
        plot_customer_segmentation(df, fig_dir),
    ]


if __name__ == "__main__":
    project_root = Path(__file__).resolve().parent.parent
    cleaned_path = project_root / "data" / "processed" / "ecommerce_sales_cleaned.csv"
    figures_dir = project_root / "reports" / "figures"
    generated = generate_all_charts(cleaned_path, figures_dir)
    for p in generated:
        print(f"Saved chart: {p}")
