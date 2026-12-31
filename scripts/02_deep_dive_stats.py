"""Compute additional deep-dive business stats and append to analysis_summary.json."""

import json
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"

df = pd.read_csv(DATA_DIR / "superstore_cleaned.csv")
with open(DATA_DIR / "analysis_summary.json", "r", encoding="utf-8") as f:
    summary = json.load(f)

total_sales = float(df["Sales"].sum())
total_profit = float(df["Profit"].sum())

q_share = (df.groupby("Order Quarter")["Sales"].sum() / total_sales * 100.0).round(2).to_dict()
q_profit_share = (df.groupby("Order Quarter")["Profit"].sum() / total_profit * 100.0).round(2).to_dict()
sep_dec_share = float(df[df["Order Month Num"].isin([9, 10, 11, 12])]["Sales"].sum() / total_sales * 100.0)
nov_dec_share = float(df[df["Order Month Num"].isin([11, 12])]["Sales"].sum() / total_sales * 100.0)

d30 = df[df["Discount"] >= 0.30]
d30_stats = {
    "lines": int(len(d30)),
    "pct_of_lines": round(len(d30) / len(df) * 100.0, 2),
    "sales": round(float(d30["Sales"].sum()), 2),
    "profit": round(float(d30["Profit"].sum()), 2),
    "loss_lines": int((d30["Profit"] < 0).sum()),
    "loss_rate_pct": round(float((d30["Profit"] < 0).mean() * 100.0), 2),
    "loss_by_category": d30.groupby("Category")["Profit"].sum().round(2).to_dict(),
}

st = df.groupby("State")[["Sales", "Profit"]].sum().sort_values("Profit")
bottom5_profit = float(st.head(5)["Profit"].sum())
ca_ny = df[df["State"].isin(["California", "New York"])]
ca_ny_sales_share = float(ca_ny["Sales"].sum() / total_sales * 100.0)
ca_ny_profit_share = float(ca_ny["Profit"].sum() / total_profit * 100.0)

# Cost basis assumption check: list_price = Sales / (1 - Discount), cogs = Sales - Profit
# Wait: for Superstore, Profit = Sales - COGS, where COGS does NOT depend on Discount!
# So when Discount is capped at 20%, new_sales = list_price * 0.80, COGS unchanged -> new_profit = new_sales - COGS
df["list_price"] = df["Sales"] / (1.0 - df["Discount"])
df["cogs"] = df["Sales"] - df["Profit"]
df["new_disc_20"] = df["Discount"].clip(upper=0.20)
df["new_sales_20"] = df["list_price"] * (1.0 - df["new_disc_20"])
df["new_profit_20"] = df["new_sales_20"] - df["cogs"]

scenarios = []
for drop_label, retention in [
    ("0% volume loss (upper bound)", 1.00),
    ("15% volume loss on 30%+ disc items", 0.85),
    ("25% volume loss on 30%+ disc items", 0.75),
    ("35% volume loss on 30%+ disc items", 0.65),
]:
    mult = df["Discount"].apply(lambda d: retention if d >= 0.30 else 1.0)
    s_new = float((df["new_sales_20"] * mult).sum())
    p_new = float((df["new_profit_20"] * mult).sum())
    scenarios.append({
        "scenario": drop_label,
        "projected_sales": round(s_new, 2),
        "projected_profit": round(p_new, 2),
        "profit_lift": round(p_new - total_profit, 2),
        "projected_margin_pct": round(p_new / s_new * 100.0, 2),
    })

# Check zero-loss sub-categories
losers = df[df["Sub-Category"].isin(["Tables", "Bookcases", "Supplies"])]
losers_summary = {
    "sales": round(float(losers["Sales"].sum()), 2),
    "profit": round(float(losers["Profit"].sum()), 2),
}

# Check West returns by category
west = df[df["Region"] == "West"]
west_ret = (
    west.groupby("Category")
    .apply(
        lambda g: pd.Series({
            "orders": int(g["Order ID"].nunique()),
            "returned_orders": int(g.loc[g["Returned"], "Order ID"].nunique()),
            "return_rate_pct": round(g.loc[g["Returned"], "Order ID"].nunique() / g["Order ID"].nunique() * 100.0, 2),
            "returned_sales": round(float(g.loc[g["Returned"], "Sales"].sum()), 2),
        }),
        include_groups=False,
    )
    .to_dict(orient="index")
)

# Check West return trend by year
west_ret_yr = (
    west.groupby("Order Year")
    .apply(
        lambda g: pd.Series({
            "orders": int(g["Order ID"].nunique()),
            "returned_orders": int(g.loc[g["Returned"], "Order ID"].nunique()),
            "return_rate_pct": round(g.loc[g["Returned"], "Order ID"].nunique() / g["Order ID"].nunique() * 100.0, 2),
        }),
        include_groups=False,
    )
    .to_dict(orient="index")
)

# Peak month
m_tot = df.groupby("Order Month Name")["Sales"].sum()
peak_month = str(m_tot.idxmax())
peak_month_sales = round(float(m_tot.max()), 2)
low_month = str(m_tot.idxmin())
low_month_sales = round(float(m_tot.min()), 2)

# Check top discount-free states
summary["deep_dive"] = {
    "quarter_sales_share_pct": q_share,
    "quarter_profit_share_pct": q_profit_share,
    "sep_dec_sales_share_pct": round(sep_dec_share, 2),
    "nov_dec_sales_share_pct": round(nov_dec_share, 2),
    "peak_month": peak_month,
    "peak_month_sales": peak_month_sales,
    "low_month": low_month,
    "low_month_sales": low_month_sales,
    "discount_30_plus": d30_stats,
    "bottom5_states_profit_sum": round(bottom5_profit, 2),
    "ca_ny_sales_share_pct": round(ca_ny_sales_share, 2),
    "ca_ny_profit_share_pct": round(ca_ny_profit_share, 2),
    "loss_subcategories_combined": losers_summary,
    "discount_cap_20_scenarios": scenarios,
    "west_returns_by_category": west_ret,
    "west_returns_by_year": {str(k): v for k, v in west_ret_yr.items()},
}

with open(DATA_DIR / "analysis_summary.json", "w", encoding="utf-8") as f:
    json.dump(summary, f, indent=2)

print(json.dumps(summary["deep_dive"], indent=2))
