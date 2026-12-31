"""Generate a clean, reproducible Jupyter Notebook (.ipynb) for FUTURE_DS_01."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def md(text: str):
    return {"cell_type": "markdown", "metadata": {}, "source": text.splitlines(keepends=True)}

def code(text: str):
    return {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": text.splitlines(keepends=True)}

nb = {
    "nbformat": 4,
    "nbformat_minor": 5,
    "metadata": {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python", "version": "3.13"},
    },
    "cells": [
        md("""# Business Sales Performance Analytics (`FUTURE_DS_01`)
**Future Interns | Data Science & Analytics Track — Task 1**

This notebook walks through the end-to-end analysis of the **Sample Superstore** retail sales dataset (2015–2018):
1. Loading & normalizing the raw multi-sheet CSV (`10,800` → `9,993` cleaned order lines + Regional Managers + Returns)
2. Executive KPI scorecard & YoY growth / seasonality analysis
3. Category & sub-category margin analysis (the Furniture margin trap)
4. Regional performance, state divergence & West return-rate escalation
5. The Discount Cliff (`r = −0.864`) & 20% discount-cap sensitivity modeling
6. Product Pareto concentration & customer segment insights"""),

        code("""import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker

plt.rcParams["text.parse_math"] = False
plt.rcParams["figure.figsize"] = (12, 5)
plt.rcParams["axes.spines.top"] = False
plt.rcParams["axes.spines.right"] = False

df = pd.read_csv("data/superstore_cleaned.csv", parse_dates=["Order Date", "Ship Date"])
managers = pd.read_csv("data/regional_managers.csv")
returns = pd.read_csv("data/returns_cleaned.csv")

print(f"Cleaned order lines : {len(df):,}")
print(f"Regional managers   : {len(managers)}")
print(f"Unique returns      : {len(returns)}")
print(f"Date range          : {df['Order Date'].min().date()} to {df['Order Date'].max().date()}")
df.head(3)"""),

        md("## 1. Headline KPI Scorecard"),
        code("""total_sales = df["Sales"].sum()
total_profit = df["Profit"].sum()
total_orders = df["Order ID"].nunique()
ret_orders = df.loc[df["Returned"], "Order ID"].nunique()

kpis = pd.Series({
    "Total Gross Sales ($)": round(total_sales, 2),
    "Net Sales Excl. Returns ($)": round(total_sales - df.loc[df["Returned"], "Sales"].sum(), 2),
    "Total Profit ($)": round(total_profit, 2),
    "Profit Margin (%)": round(total_profit / total_sales * 100, 2),
    "Total Orders": total_orders,
    "Unique Customers": df["Customer ID"].nunique(),
    "Average Order Value ($)": round(total_sales / total_orders, 2),
    "Avg Discount (%)": round(df["Discount"].mean() * 100, 2),
    "Loss-Making Lines (%)": round(df["Is Loss"].mean() * 100, 2),
    "Order Return Rate (%)": round(ret_orders / total_orders * 100, 2),
})
kpis"""),

        md("## 2. Annual Revenue, Profit & YoY Growth"),
        code("""yearly = df.groupby("Order Year").agg(
    Sales=("Sales", "sum"),
    Profit=("Profit", "sum"),
    Orders=("Order ID", "nunique"),
)
yearly["Margin %"] = yearly["Profit"] / yearly["Sales"] * 100
yearly["YoY Sales %"] = yearly["Sales"].pct_change() * 100
yearly["YoY Profit %"] = yearly["Profit"].pct_change() * 100
yearly.round(2)"""),

        md("## 3. Category & Sub-Category Margin Trap"),
        code("""cat = df.groupby("Category").agg(
    Sales=("Sales", "sum"),
    Profit=("Profit", "sum"),
    Avg_Discount=("Discount", "mean"),
)
cat["Rev Share %"] = cat["Sales"] / total_sales * 100
cat["Profit Share %"] = cat["Profit"] / total_profit * 100
cat["Margin %"] = cat["Profit"] / cat["Sales"] * 100
cat["Avg Disc %"] = cat["Avg_Discount"] * 100
display(cat.drop(columns="Avg_Discount").round(2))

sub = df.groupby(["Category", "Sub-Category"]).agg(
    Sales=("Sales", "sum"),
    Profit=("Profit", "sum"),
    Avg_Disc_Pct=("Discount", lambda s: s.mean() * 100),
    Loss_Rate_Pct=("Is Loss", lambda s: s.mean() * 100),
).sort_values("Profit", ascending=False)
sub["Margin %"] = sub["Profit"] / sub["Sales"] * 100
sub.round(2)"""),

        md("## 4. The Discount Cliff & 20% Cap Sensitivity Analysis"),
        code("""print(f"Discount vs Profit Margin correlation: r = {df['Discount'].corr(df['Profit Margin %']):.3f}")

bucket_order = ["0% (No Disc)", "10–15%", "20%", "30–40%", "50–80%"]
disc_summary = df.groupby("Discount Bucket").agg(
    Lines=("Row ID", "count"),
    Sales=("Sales", "sum"),
    Profit=("Profit", "sum"),
    Loss_Rate_Pct=("Is Loss", lambda s: s.mean() * 100),
).reindex(bucket_order)
disc_summary["Margin %"] = disc_summary["Profit"] / disc_summary["Sales"] * 100
display(disc_summary.round(2))

# Sensitivity: cap discounts at 20% (constant unit COGS = Sales - Profit)
list_price = df["Sales"] / (1 - df["Discount"])
cogs = df["Sales"] - df["Profit"]
new_sales_20 = list_price * (1 - df["Discount"].clip(upper=0.20))
new_profit_20 = new_sales_20 - cogs

for retention in [1.00, 0.85, 0.75, 0.65]:
    mult = np.where(df["Discount"] >= 0.30, retention, 1.0)
    s_new = (new_sales_20 * mult).sum()
    p_new = (new_profit_20 * mult).sum()
    print(f"Retention {int(retention*100)}%: Profit=${p_new:,.0f} (Lift: +${p_new-total_profit:,.0f}, Margin: {p_new/s_new*100:.2f}%)")"""),

        md("## 5. Regional Performance & West Return Escalation"),
        code("""reg = df.groupby(["Region", "Regional Manager"]).agg(
    Sales=("Sales", "sum"),
    Profit=("Profit", "sum"),
    Orders=("Order ID", "nunique"),
    Avg_Disc_Pct=("Discount", lambda s: s.mean() * 100),
    Returned_Orders=("Order ID", lambda s: s[df.loc[s.index, "Returned"]].nunique()),
)
reg["Margin %"] = reg["Profit"] / reg["Sales"] * 100
reg["Return Rate %"] = reg["Returned_Orders"] / reg["Orders"] * 100
display(reg.sort_values("Profit", ascending=False).round(2))

# West return rate year-over-year
west = df[df["Region"] == "West"]
west_yr = west.groupby("Order Year").agg(
    Orders=("Order ID", "nunique"),
    Returned=("Order ID", lambda s: s[west.loc[s.index, "Returned"]].nunique()),
)
west_yr["Return Rate %"] = west_yr["Returned"] / west_yr["Orders"] * 100
west_yr.round(2)"""),

        md("""## 6. Executive Conclusions
- **Enforce a 20% discount cap guardrail** (estimated **+$190K–$219K** 4-year profit lift).
- **Launch a West Region returns root-cause audit** (return rate climbed **9.6% → 13.2%**).
- **Restructure Tables & Bookcases pricing/shipping** (**−$21.2K** combined loss).
- **Scale Copiers, Accessories, Paper & Home Office segment** ahead of the **Sep–Dec peak (51.6% of annual sales)**.

*See `dashboard/index.html` for the interactive cross-filtered dashboard and `reports/EXECUTIVE_REPORT.md` for the full client deliverable.*"""),
    ],
}

out = ROOT / "Superstore_Sales_Analysis.ipynb"
out.write_text(json.dumps(nb, indent=2), encoding="utf-8")
print(f"Wrote notebook: {out} ({out.stat().st_size / 1024:.1f} KB)")
