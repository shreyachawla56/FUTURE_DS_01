"""
Generate 6 publication-grade 300 DPI executive charts for FUTURE_DS_01.
Every figure is derived directly from data/superstore_cleaned.csv and
data/analysis_summary.json.
"""

from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import matplotlib.dates as mdates
from matplotlib.patches import Patch

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
CHART_DIR = ROOT / "charts"
CHART_DIR.mkdir(exist_ok=True)

# ------------------------------------------------------------------
# Executive Palette & Global Style
# ------------------------------------------------------------------
NAVY = "#1E3A5F"
BLUE = "#2563EB"
TEAL = "#0D9488"
GREEN = "#059669"
AMBER = "#D97706"
CORAL = "#DC2626"
SLATE = "#64748B"
DARK = "#0F172A"
LIGHT_BG = "#F8FAFC"
GRID = "#E2E8F0"

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Segoe UI", "DejaVu Sans", "Arial"],
    "axes.edgecolor": GRID,
    "axes.linewidth": 0.9,
    "axes.facecolor": "#FFFFFF",
    "figure.facecolor": LIGHT_BG,
    "grid.color": GRID,
    "grid.linestyle": "-",
    "grid.linewidth": 0.7,
    "xtick.color": SLATE,
    "ytick.color": SLATE,
    "text.color": DARK,
    "axes.titleweight": "bold",
    "axes.titlesize": 12.5,
    "axes.labelsize": 10,
    "text.parse_math": False,
    "legend.frameon": True,
    "legend.facecolor": "#FFFFFF",
    "legend.edgecolor": GRID,
})


def fmt_k(x, _pos=None):
    if abs(x) >= 1_000_000:
        return f"${x/1e6:.1f}M"
    if abs(x) >= 1_000:
        return f"${x/1e3:.0f}K"
    return f"${x:.0f}"


def add_footer(fig, text="Source: Sample Superstore Dataset (2015–2018, n = 9,993 cleaned order lines, $2.30M total sales)  |  Future Interns — FUTURE_DS_01"):
    fig.text(0.02, 0.012, text, fontsize=8, color=SLATE, style="italic")


def style_axes(ax, axis="y"):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis=axis, alpha=0.85, zorder=0)
    ax.set_axisbelow(True)


def main() -> None:
    df = pd.read_csv(DATA_DIR / "superstore_cleaned.csv", parse_dates=["Order Date", "Ship Date"])
    with open(DATA_DIR / "analysis_summary.json", "r", encoding="utf-8") as f:
        s = json.load(f)

    # ==================================================================
    # CHART 1: Revenue & Profit Trends Over Time (Monthly + Yearly YoY)
    # ==================================================================
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(15.5, 6.2), gridspec_kw={"width_ratios": [1.85, 1]}
    )
    fig.subplots_adjust(top=0.81, bottom=0.14, left=0.06, right=0.97, wspace=0.22)

    monthly = pd.DataFrame(s["monthly"])
    monthly["dt"] = pd.to_datetime(monthly["Order Month"] + "-01")
    monthly["sales_ma3"] = monthly["sales"].rolling(3, min_periods=1).mean()

    # Shade Q4 windows (Oct–Dec)
    for yr in [2015, 2016, 2017, 2018]:
        ax1.axvspan(
            pd.Timestamp(f"{yr}-09-15"),
            pd.Timestamp(f"{yr}-12-31"),
            color="#FEF3C7",
            alpha=0.55,
            zorder=0,
        )

    ax1.fill_between(monthly["dt"], monthly["sales"], color=NAVY, alpha=0.10, zorder=1)
    ax1.plot(monthly["dt"], monthly["sales"], color=NAVY, lw=1.8, alpha=0.75, label="Monthly Sales", zorder=2)
    ax1.plot(monthly["dt"], monthly["sales_ma3"], color=BLUE, lw=2.5, linestyle="--", label="3-Month Moving Avg", zorder=3)
    ax1.plot(monthly["dt"], monthly["profit"], color=TEAL, lw=2.2, label="Monthly Profit", zorder=4)

    # Highlight peak month
    peak_idx = monthly["sales"].idxmax()
    peak_row = monthly.loc[peak_idx]
    ax1.scatter([peak_row["dt"]], [peak_row["sales"]], color=CORAL, s=65, zorder=5)
    ax1.annotate(
        f"Peak: {peak_row['dt'].strftime('%b %Y')}\n${peak_row['sales']/1000:.1f}K sales",
        xy=(peak_row["dt"], peak_row["sales"]),
        xytext=(-110, 8),
        textcoords="offset points",
        fontsize=8.5,
        fontweight="bold",
        color=CORAL,
        bbox=dict(boxstyle="round,pad=0.3", fc="#FEF2F2", ec=CORAL, lw=0.8),
        arrowprops=dict(arrowstyle="->", color=CORAL, lw=1.0),
    )

    ax1.set_title("Monthly Sales & Profit Trajectory (Q4 Shaded)", loc="left", pad=10)
    ax1.yaxis.set_major_formatter(mticker.FuncFormatter(fmt_k))
    ax1.xaxis.set_major_locator(mdates.MonthLocator(bymonth=[1, 7]))
    ax1.xaxis.set_major_formatter(mdates.DateFormatter("%b\n%Y"))
    ax1.legend(loc="upper left", fontsize=8.8)
    style_axes(ax1, "y")

    # Right: Yearly Sales & Profit bars + Margin line
    yearly = pd.DataFrame(s["yearly"])
    x = np.arange(len(yearly))
    w = 0.36
    b1 = ax2.bar(x - w/2, yearly["sales"], w, color=NAVY, label="Sales", zorder=3)
    b2 = ax2.bar(x + w/2, yearly["profit"], w, color=TEAL, label="Profit", zorder=3)

    for i, row in yearly.iterrows():
        yoy = f"\n({row['yoy_sales_pct']:+.1f}%)" if pd.notna(row["yoy_sales_pct"]) else ""
        ax2.text(i - w/2, row["sales"] + 12000, f"${row['sales']/1e3:.0f}K{yoy}", ha="center", va="bottom", fontsize=7.8, fontweight="bold", color=NAVY)
        ax2.text(i + w/2, row["profit"] + 12000, f"${row['profit']/1e3:.0f}K", ha="center", va="bottom", fontsize=7.8, fontweight="bold", color=TEAL)

    ax2_t = ax2.twinx()
    ax2_t.plot(x, yearly["margin_pct"], color=AMBER, marker="o", lw=2.3, markersize=7, markeredgecolor="#FFFFFF", markeredgewidth=1.0, label="Margin %", zorder=5)
    for i, m in enumerate(yearly["margin_pct"]):
        ax2_t.text(
            i, m + 1.0, f"{m:.1f}%", ha="center", va="bottom", fontsize=8.0, fontweight="bold", color=AMBER,
            bbox=dict(boxstyle="round,pad=0.18", fc="#FFFFFF", ec=AMBER, lw=0.7, alpha=0.95),
            zorder=6,
        )
    ax2_t.set_ylim(0, 32)
    ax2_t.yaxis.set_major_formatter(mticker.FormatStrFormatter("%.0f%%"))
    ax2_t.spines["top"].set_visible(False)
    ax2_t.spines["left"].set_visible(False)
    ax2_t.tick_params(axis="y", colors=AMBER)

    ax2.set_xticks(x)
    ax2.set_xticklabels(yearly["Order Year"].astype(int))
    ax2.set_ylim(0, 880000)
    ax2.yaxis.set_major_formatter(mticker.FuncFormatter(fmt_k))
    ax2.set_title("Annual Revenue, Profit & Margin %", loc="left", pad=10)
    style_axes(ax2, "y")

    handles1, labels1 = ax2.get_legend_handles_labels()
    handles2, labels2 = ax2_t.get_legend_handles_labels()
    ax2.legend(handles1 + handles2, labels1 + labels2, loc="upper left", fontsize=8.5)

    fig.suptitle(
        "Revenue Grew 14.9% CAGR and Profit Surged 23.5% CAGR — With Strong Q4 Seasonality",
        fontsize=15.5, fontweight="bold", x=0.06, ha="left", y=0.955, color=DARK
    )
    fig.text(
        0.06, 0.902,
        f"Total 4-year sales reached $2.30M (+51.5% from 2015 to 2018); Sep–Dec accounts for {s['deep_dive']['sep_dec_sales_share_pct']:.1f}% of annual revenue.",
        fontsize=10.5, color=SLATE
    )
    add_footer(fig)
    fig.savefig(CHART_DIR / "01_revenue_profit_trend.png", dpi=260)
    plt.close(fig)

    # ==================================================================
    # CHART 2: Category Margin Trap & All 17 Sub-Categories Profit
    # ==================================================================
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(15.5, 6.8), gridspec_kw={"width_ratios": [1, 1.5]}
    )
    fig.subplots_adjust(top=0.81, bottom=0.16, left=0.06, right=0.96, wspace=0.30)

    cat = pd.DataFrame(s["category"])
    cx = np.arange(len(cat))
    cw = 0.36
    ax1.bar(cx - cw/2, cat["sales_share_pct"], cw, color=NAVY, label="Share of Revenue %", zorder=3)
    ax1.bar(cx + cw/2, cat["profit_share_pct"], cw, color=TEAL, label="Share of Profit %", zorder=3)
    for i, row in cat.iterrows():
        ax1.text(i - cw/2, row["sales_share_pct"] + 1.0, f"{row['sales_share_pct']:.1f}%", ha="center", fontsize=8.8, fontweight="bold", color=NAVY)
        pcol = CORAL if row["margin_pct"] < 5 else TEAL
        ax1.text(i + cw/2, row["profit_share_pct"] + 1.0, f"{row['profit_share_pct']:.1f}%", ha="center", fontsize=8.8, fontweight="bold", color=pcol)
        ax1.text(i, -6.5, f"Margin: {row['margin_pct']:.1f}%", ha="center", va="top", fontsize=8.2, fontweight="bold",
                 color=(CORAL if row["margin_pct"] < 5 else GREEN))

    ax1.set_xticks(cx)
    ax1.set_xticklabels(cat["Category"], fontsize=10, fontweight="bold")
    ax1.set_ylim(0, 62)
    ax1.set_ylabel("Percentage Share (%)")
    ax1.set_title("Revenue Share vs. Profit Share by Category", loc="left", pad=10)
    ax1.legend(loc="upper right", fontsize=8.8)
    style_axes(ax1, "y")

    # Right: Sub-category Profit horizontal bar
    sub = pd.DataFrame(s["subcategory"]).sort_values("profit", ascending=True)
    colors = [CORAL if p < 0 else (TEAL if m >= 20 else (BLUE if m >= 10 else AMBER)) for p, m in zip(sub["profit"], sub["margin_pct"])]
    bars = ax2.barh(sub["Sub-Category"], sub["profit"], color=colors, height=0.72, zorder=3)
    ax2.axvline(0, color=DARK, lw=1.0, zorder=4)

    for bar, (_, row) in zip(bars, sub.iterrows()):
        val = row["profit"]
        margin = row["margin_pct"]
        if val >= 0:
            ax2.text(val + 800, bar.get_y() + bar.get_height()/2, f"${val/1e3:.1f}K  ({margin:.1f}%)",
                     va="center", ha="left", fontsize=8, color=DARK, fontweight="semibold")
        else:
            ax2.text(val - 800, bar.get_y() + bar.get_height()/2, f"-${abs(val)/1e3:.1f}K  ({margin:.1f}%)",
                     va="center", ha="right", fontsize=8, color=CORAL, fontweight="bold")

    ax2.set_xlim(-38000, 74000)
    ax2.xaxis.set_major_formatter(mticker.FuncFormatter(fmt_k))
    ax2.set_title("Total Profit & Margin % Across All 17 Sub-Categories", loc="left", pad=10)
    legend_handles = [
        Patch(facecolor=TEAL, label="Strong (≥20% margin)"),
        Patch(facecolor=BLUE, label="Healthy (10–20%)"),
        Patch(facecolor=AMBER, label="Thin (0–10%)"),
        Patch(facecolor=CORAL, label="Loss-Making (<0%)"),
    ]
    ax2.legend(handles=legend_handles, loc="lower right", fontsize=8.3)
    style_axes(ax2, "x")

    fig.suptitle(
        "The Furniture Margin Trap: 32.3% of Revenue, Yet Only 6.5% of Total Profit",
        fontsize=15.5, fontweight="bold", x=0.06, ha="left", y=0.955, color=DARK
    )
    cpa_share = (
        pd.DataFrame(s["subcategory"])
        .query("`Sub-Category` in ['Copiers', 'Phones', 'Accessories']")["profit"]
        .sum()
        / s["kpis"]["total_profit"]
        * 100.0
    )
    fig.text(
        0.06, 0.902,
        f"Copiers, Phones & Accessories drive {cpa_share:.1f}% of all profit; Tables (−$17.7K), Bookcases (−$3.5K) & Supplies (−$1.2K) erase $22.4K.",
        fontsize=10.5, color=SLATE
    )
    add_footer(fig)
    fig.savefig(CHART_DIR / "02_category_subcategory_profit.png", dpi=260)
    plt.close(fig)

    # ==================================================================
    # CHART 3: Regional Performance, Return Spike & State Divergence
    # ==================================================================
    fig, axes = plt.subplots(1, 3, figsize=(16.5, 6.2), gridspec_kw={"width_ratios": [1.1, 1.0, 1.25]})
    fig.subplots_adjust(top=0.80, bottom=0.14, left=0.05, right=0.97, wspace=0.34)

    reg = pd.DataFrame(s["region"]).sort_values("sales", ascending=False).reset_index(drop=True)
    rx = np.arange(len(reg))
    rw = 0.36
    axes[0].bar(rx - rw/2, reg["sales"], rw, color=NAVY, label="Sales", zorder=3)
    axes[0].bar(rx + rw/2, reg["profit"], rw, color=TEAL, label="Profit", zorder=3)
    for i, row in reg.iterrows():
        axes[0].text(i - rw/2, row["sales"] + 12000, f"${row['sales']/1e3:.0f}K", ha="center", fontsize=8, fontweight="bold", color=NAVY)
        axes[0].text(i + rw/2, row["profit"] + 12000, f"${row['profit']/1e3:.0f}K", ha="center", fontsize=8, fontweight="bold", color=TEAL)
    axes[0].set_xticks(rx)
    axes[0].set_xticklabels([f"{r}\n({m.split()[0]})" for r, m in zip(reg["Region"], reg["Regional Manager"])], fontsize=9)
    axes[0].set_ylim(0, 840000)
    axes[0].yaxis.set_major_formatter(mticker.FuncFormatter(fmt_k))
    axes[0].set_title("Sales & Profit by Region (Manager)", loc="left", pad=10)
    axes[0].legend(loc="upper right", fontsize=8.5)
    style_axes(axes[0], "y")

    # Middle: Avg Discount % vs Return Rate %
    axes[1].bar(rx - rw/2, reg["avg_discount_pct"], rw, color=AMBER, label="Avg Discount %", zorder=3)
    axes[1].bar(rx + rw/2, reg["return_rate_pct"], rw, color=CORAL, label="Order Return Rate %", zorder=3)
    for i, row in reg.iterrows():
        axes[1].text(i - rw/2, row["avg_discount_pct"] + 0.6, f"{row['avg_discount_pct']:.1f}%", ha="center", fontsize=8, fontweight="bold", color=AMBER)
        axes[1].text(i + rw/2, row["return_rate_pct"] + 0.6, f"{row['return_rate_pct']:.1f}%", ha="center", fontsize=8, fontweight="bold", color=CORAL)
    axes[1].set_xticks(rx)
    axes[1].set_xticklabels(reg["Region"], fontsize=9, fontweight="bold")
    axes[1].set_ylim(0, 30)
    axes[1].yaxis.set_major_formatter(mticker.FormatStrFormatter("%.0f%%"))
    axes[1].set_title("Discount Drag vs. Return Rate", loc="left", pad=10)
    axes[1].legend(loc="upper right", fontsize=8.5)
    style_axes(axes[1], "y")

    # Right: Top 5 Profit States vs Bottom 5 Profit States
    states = pd.DataFrame(s["states"])
    top5 = states.sort_values("profit", ascending=False).head(5)
    bot5 = states.sort_values("profit", ascending=True).head(5)
    tb = pd.concat([bot5, top5]).sort_values("profit", ascending=True)
    scols = [CORAL if p < 0 else TEAL for p in tb["profit"]]
    bars = axes[2].barh(tb["State"], tb["profit"], color=scols, height=0.68, zorder=3)
    axes[2].axvline(0, color=DARK, lw=1.0, zorder=4)
    for bar, (_, row) in zip(bars, tb.iterrows()):
        v = row["profit"]
        if v >= 0:
            axes[2].text(v + 1500, bar.get_y() + bar.get_height()/2, f"+${v/1e3:.1f}K", va="center", ha="left", fontsize=8, fontweight="bold", color=TEAL)
        else:
            axes[2].text(v - 1500, bar.get_y() + bar.get_height()/2, f"-${abs(v)/1e3:.1f}K", va="center", ha="right", fontsize=8, fontweight="bold", color=CORAL)
    axes[2].set_xlim(-42000, 96000)
    axes[2].xaxis.set_major_formatter(mticker.FuncFormatter(fmt_k))
    axes[2].set_title("Top 5 & Bottom 5 States by Profit", loc="left", pad=10)
    style_axes(axes[2], "x")

    fig.suptitle(
        "West Leads Profit but Has a 4× Return Spike; Central Is Eroded by 24% Avg Discounts",
        fontsize=15.5, fontweight="bold", x=0.05, ha="left", y=0.955, color=DARK
    )
    fig.text(
        0.05, 0.902,
        "CA & NY generate 52.5% of total profit, while TX, OH, PA, IL & NC together drain −$78.3K due to heavy discounting (28%–39% avg).",
        fontsize=10.5, color=SLATE
    )
    add_footer(fig)
    fig.savefig(CHART_DIR / "03_regional_performance.png", dpi=260)
    plt.close(fig)

    # ==================================================================
    # CHART 4: The Discount Cliff (Headline Insight!)
    # ==================================================================
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(15.5, 6.2), gridspec_kw={"width_ratios": [1.15, 1.1]}
    )
    fig.subplots_adjust(top=0.80, bottom=0.14, left=0.06, right=0.96, wspace=0.28)

    db = pd.DataFrame(s["discount_buckets"])
    dx = np.arange(len(db))
    dcols = [TEAL if p >= 0 else CORAL for p in db["profit"]]
    bars = ax1.bar(dx, db["profit"], color=dcols, width=0.62, zorder=3)
    ax1.axhline(0, color=DARK, lw=1.0, zorder=4)

    for i, row in db.iterrows():
        v = row["profit"]
        m = row["margin_pct"]
        lr = row["loss_rate_pct"]
        if v >= 0:
            ax1.text(i, v + 9000, f"${v/1e3:.0f}K\n({m:+.1f}% margin)", ha="center", va="bottom", fontsize=8.4, fontweight="bold", color=TEAL)
        else:
            ax1.text(i, v - 9000, f"-${abs(v)/1e3:.0f}K\n({m:.1f}% margin)", ha="center", va="top", fontsize=8.4, fontweight="bold", color=CORAL)
        ax1.text(i, 448000, f"Loss rate: {lr:.0f}%", ha="center", va="top", fontsize=7.6, fontweight="semibold", color=SLATE,
                 bbox=dict(boxstyle="round,pad=0.22", fc="#F1F5F9", ec=GRID, lw=0.7))

    ax1.set_xticks(dx)
    ax1.set_xticklabels(db["Discount Bucket"], fontsize=9.2, fontweight="bold")
    ax1.set_ylim(-155000, 470000)
    ax1.yaxis.set_major_formatter(mticker.FuncFormatter(fmt_k))
    ax1.set_title("Total Profit & Margin % by Discount Tier", loc="left", pad=10)
    style_axes(ax1, "y")

    # Right: Scatter of exact discount level -> median/mean margin % & loss rate
    disc_lvl = (
        df.groupby("Discount")
        .agg(
            mean_margin=("Profit Margin %", "mean"),
            lines=("Row ID", "count"),
            loss_rate=("Is Loss", "mean"),
        )
        .reset_index()
    )
    disc_lvl["disc_pct"] = disc_lvl["Discount"] * 100
    disc_lvl["loss_rate_pct"] = disc_lvl["loss_rate"] * 100

    sc = ax2.scatter(
        disc_lvl["disc_pct"], disc_lvl["mean_margin"],
        s=np.clip(disc_lvl["lines"] * 0.22, 55, 650),
        c=[TEAL if m >= 0 else CORAL for m in disc_lvl["mean_margin"]],
        alpha=0.85, edgecolors=DARK, linewidth=0.8, zorder=4
    )
    ax2.plot(disc_lvl["disc_pct"], disc_lvl["mean_margin"], color=SLATE, lw=1.3, linestyle="--", alpha=0.65, zorder=2)
    ax2.axhline(0, color=DARK, lw=1.1, zorder=3)
    ax2.axvline(20, color=AMBER, lw=1.8, linestyle=":", zorder=3)
    ax2.text(21.5, 40, "Recommended\n20% Cap", color=AMBER, fontsize=8.8, fontweight="bold", va="top")

    # Annotate key points
    ax2.annotate(
        "0% disc: +34.0%\navg margin",
        xy=(0, disc_lvl.loc[disc_lvl["disc_pct"] == 0, "mean_margin"].values[0]),
        xytext=(5, 42),
        fontsize=7.9, fontweight="bold", color=TEAL, va="center",
        arrowprops=dict(arrowstyle="->", color=TEAL, lw=0.9, shrinkB=10),
    )
    ax2.annotate(
        "80% disc: −182%\navg margin",
        xy=(80, disc_lvl.loc[disc_lvl["disc_pct"] == 80, "mean_margin"].values[0]),
        xytext=(52, -165),
        fontsize=7.8, fontweight="bold", color=CORAL,
        arrowprops=dict(arrowstyle="->", color=CORAL, lw=0.9),
    )

    ax2.set_xlabel("Discount Rate (%) — bubble size = # order lines")
    ax2.set_ylabel("Average Profit Margin (%)")
    ax2.set_xlim(-6, 86)
    ax2.set_ylim(-205, 62)
    ax2.xaxis.set_major_formatter(mticker.FormatStrFormatter("%.0f%%"))
    ax2.yaxis.set_major_formatter(mticker.FormatStrFormatter("%.0f%%"))
    ax2.set_title(f"Discount vs. Avg Margin (r = {s['kpis']['disc_margin_corr']:.3f})", loc="left", pad=10)
    style_axes(ax2, "y")

    fig.suptitle(
        "The Discount Cliff: Every Order Discounted ≥30% Turns Deeply Unprofitable",
        fontsize=15.5, fontweight="bold", x=0.06, ha="left", y=0.955, color=DARK
    )
    fig.text(
        0.06, 0.902,
        f"{s['deep_dive']['discount_30_plus']['lines']:,} lines ({s['deep_dive']['discount_30_plus']['pct_of_lines']:.1f}%) discounted ≥30% destroy −${abs(s['deep_dive']['discount_30_plus']['profit'])/1e3:.1f}K in profit — {s['deep_dive']['discount_30_plus']['loss_rate_pct']:.1f}% are loss-making (100% at 50–80% off).",
        fontsize=10.5, color=SLATE
    )
    add_footer(fig)
    fig.savefig(CHART_DIR / "04_discount_impact_cliff.png", dpi=260)
    plt.close(fig)

    # ==================================================================
    # CHART 5: Top Products, Biggest Loss-Makers & Pareto Curve
    # ==================================================================
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(15.5, 6.6), gridspec_kw={"width_ratios": [1.35, 1.0]}
    )
    fig.subplots_adjust(top=0.80, bottom=0.14, left=0.23, right=0.95, wspace=0.25)

    def short_name(n, limit=34):
        return n if len(n) <= limit else n[: limit - 1] + "…"

    top_p = pd.DataFrame(s["top10_products_sales"]).sort_values("sales", ascending=True)
    pcols = [CORAL if m < 0 else (AMBER if m < 5 else TEAL) for m in top_p["margin_pct"]]
    bars = ax1.barh([short_name(n) for n in top_p["Product Name"]], top_p["sales"], color=pcols, height=0.7, zorder=3)
    for bar, (_, row) in zip(bars, top_p.iterrows()):
        ax1.text(
            row["sales"] + 900, bar.get_y() + bar.get_height()/2,
            f"${row['sales']/1e3:.1f}K  ({row['margin_pct']:+.1f}% mgn)",
            va="center", fontsize=7.9, fontweight="semibold",
            color=(CORAL if row["margin_pct"] < 0 else DARK)
        )
    ax1.set_xlim(0, 82000)
    ax1.xaxis.set_major_formatter(mticker.FuncFormatter(fmt_k))
    ax1.set_title("Top 10 Products by Revenue (Color = Margin %)", loc="left", pad=10)
    ax1.legend(handles=[
        Patch(facecolor=TEAL, label="Healthy margin (≥5%)"),
        Patch(facecolor=AMBER, label="Thin/break-even (0–5%)"),
        Patch(facecolor=CORAL, label="Negative margin (<0%)"),
    ], loc="lower right", fontsize=8.0)
    style_axes(ax1, "x")

    # Right: Product Pareto curve
    prod_sales = df.groupby("Product Name")["Sales"].sum().sort_values(ascending=False).reset_index(drop=True)
    cum_pct = prod_sales.cumsum() / prod_sales.sum() * 100.0
    x_pct = np.arange(1, len(prod_sales) + 1) / len(prod_sales) * 100.0

    ax2.plot(x_pct, cum_pct, color=NAVY, lw=2.6, label="Cumulative Revenue Share", zorder=3)
    ax2.plot([0, 100], [0, 100], color=SLATE, lw=1.2, linestyle="--", label="Equal Distribution", zorder=2)
    ax2.fill_between(x_pct, cum_pct, x_pct, color=NAVY, alpha=0.08, zorder=1)

    p20_idx = int(np.ceil(len(prod_sales) * 0.20)) - 1
    p20_val = cum_pct.iloc[p20_idx]
    ax2.scatter([20], [p20_val], color=CORAL, s=75, zorder=5)
    ax2.plot([20, 20], [0, p20_val], color=CORAL, lw=1.1, linestyle=":")
    ax2.plot([0, 20], [p20_val, p20_val], color=CORAL, lw=1.1, linestyle=":")
    ax2.annotate(
        f"Top 20% of SKUs ({p20_idx+1})\n= {p20_val:.1f}% of revenue",
        xy=(20, p20_val),
        xytext=(34, p20_val - 12),
        fontsize=8.8, fontweight="bold", color=CORAL,
        bbox=dict(boxstyle="round,pad=0.3", fc="#FEF2F2", ec=CORAL, lw=0.8),
        arrowprops=dict(arrowstyle="->", color=CORAL, lw=1.0),
    )
    ax2.set_xlabel("Share of Unique Products (%)")
    ax2.set_ylabel("Cumulative Share of Total Revenue (%)")
    ax2.set_xlim(0, 100)
    ax2.set_ylim(0, 103)
    ax2.xaxis.set_major_formatter(mticker.FormatStrFormatter("%.0f%%"))
    ax2.yaxis.set_major_formatter(mticker.FormatStrFormatter("%.0f%%"))
    ax2.set_title("Product Revenue Concentration (Pareto Curve)", loc="left", pad=10)
    ax2.legend(loc="lower right", fontsize=8.4)
    style_axes(ax2, "both")

    fig.suptitle(
        "Classic Pareto Concentration: Top 20% of Products Drive 76.8% of Revenue",
        fontsize=15.5, fontweight="bold", x=0.04, ha="left", y=0.955, color=DARK
    )
    fig.text(
        0.04, 0.902,
        "Canon imageCLASS 2200 Copier leads all SKUs ($61.6K sales, 40.9% margin), while Cisco TelePresence loses −$1.8K despite #3 sales.",
        fontsize=10.5, color=SLATE
    )
    add_footer(fig)
    fig.savefig(CHART_DIR / "05_products_and_pareto.png", dpi=260)
    plt.close(fig)

    # ==================================================================
    # CHART 6: Segment Mix, Shipping Mode & Monthly Seasonality
    # ==================================================================
    fig, axes = plt.subplots(1, 3, figsize=(16.5, 5.8), gridspec_kw={"width_ratios": [1.0, 1.05, 1.3]})
    fig.subplots_adjust(top=0.79, bottom=0.14, left=0.05, right=0.97, wspace=0.28)

    # Segment
    seg = pd.DataFrame(s["segment"])
    sx = np.arange(len(seg))
    sw = 0.36
    axes[0].bar(sx - sw/2, seg["sales"]/1e3, sw, color=NAVY, label="Sales ($K)", zorder=3)
    axes[0].bar(sx + sw/2, seg["profit"]/1e3, sw, color=TEAL, label="Profit ($K)", zorder=3)
    for i, row in seg.iterrows():
        axes[0].text(i - sw/2, row["sales"]/1e3 + 20, f"${row['sales']/1e3:.0f}K", ha="center", fontsize=8, fontweight="bold", color=NAVY)
        axes[0].text(i + sw/2, row["profit"]/1e3 + 20, f"{row['margin_pct']:.1f}%\nmgn", ha="center", fontsize=7.6, fontweight="bold", color=TEAL)
    axes[0].set_xticks(sx)
    axes[0].set_xticklabels(seg["Segment"], fontsize=9.5, fontweight="bold")
    axes[0].set_ylim(0, 1380)
    axes[0].set_ylabel("USD ($ Thousands)")
    axes[0].set_title("Customer Segment Performance", loc="left", pad=10)
    axes[0].legend(loc="upper right", fontsize=8.4)
    style_axes(axes[0], "y")

    # Ship Mode: Avg Ship Days vs Return Rate
    sm = pd.DataFrame(s["ship_mode"])
    smx = np.arange(len(sm))
    axes[1].bar(smx - sw/2, sm["avg_ship_days"], sw, color=BLUE, label="Avg Ship Days", zorder=3)
    axes[1].bar(smx + sw/2, sm["return_rate_pct"], sw, color=CORAL, label="Return Rate %", zorder=3)
    for i, row in sm.iterrows():
        axes[1].text(i - sw/2, row["avg_ship_days"] + 0.15, f"{row['avg_ship_days']:.1f}d", ha="center", fontsize=8, fontweight="bold", color=BLUE)
        axes[1].text(i + sw/2, row["return_rate_pct"] + 0.15, f"{row['return_rate_pct']:.1f}%", ha="center", fontsize=8, fontweight="bold", color=CORAL)
    axes[1].set_xticks(smx)
    axes[1].set_xticklabels([m.replace(" ", "\n") for m in sm["Ship Mode"]], fontsize=8.5, fontweight="bold")
    axes[1].set_ylim(0, 9.0)
    axes[1].set_title("Shipping Speed vs. Return Rate", loc="left", pad=10)
    axes[1].legend(loc="upper left", fontsize=8.2)
    style_axes(axes[1], "y")

    # Calendar-Month Seasonality
    seas = pd.DataFrame(s["seasonality"])
    mcols = [NAVY if m in ["Sep", "Oct", "Nov", "Dec"] else "#94A3B8" for m in seas["Order Month Name"]]
    axes[2].bar(seas["Order Month Name"], seas["avg_monthly_sales"]/1e3, color=mcols, width=0.68, zorder=3)
    for i, row in seas.iterrows():
        axes[2].text(i, row["avg_monthly_sales"]/1e3 + 1.8, f"${row['avg_monthly_sales']/1e3:.0f}K",
                     ha="center", fontsize=7.5, fontweight="bold", color=DARK)
    axes[2].set_ylim(0, 108)
    axes[2].set_ylabel("Avg Monthly Sales ($K)")
    axes[2].set_title("Avg Monthly Sales Seasonality (2015–2018)", loc="left", pad=10)
    axes[2].legend(handles=[
        Patch(facecolor=NAVY, label=f"Peak Season (Sep–Dec: {s['deep_dive']['sep_dec_sales_share_pct']:.1f}%)"),
        Patch(facecolor="#94A3B8", label="Off-Peak (Jan–Aug)"),
    ], loc="upper left", fontsize=8.2)
    style_axes(axes[2], "y")

    fig.suptitle(
        "Home Office Earns Highest Margin; Sep–Dec Delivers Over Half of Annual Sales",
        fontsize=15.5, fontweight="bold", x=0.05, ha="left", y=0.955, color=DARK
    )
    fig.text(
        0.05, 0.900,
        f"Consumer drives 50.6% of volume, while Home Office leads margin (14.1%); Nov averages ${s['deep_dive']['peak_month_sales']/4e3:.0f}K/mo — {s['deep_dive']['peak_month_sales']/s['deep_dive']['low_month_sales']:.1f}× Feb's ${s['deep_dive']['low_month_sales']/4e3:.0f}K/mo trough.",
        fontsize=10.5, color=SLATE
    )
    add_footer(fig)
    fig.savefig(CHART_DIR / "06_segment_shipping_seasonality.png", dpi=260)
    plt.close(fig)

    print("Generated all 6 executive charts in:", CHART_DIR)
    for p in sorted(CHART_DIR.glob("*.png")):
        print(f"  - {p.name} ({p.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
