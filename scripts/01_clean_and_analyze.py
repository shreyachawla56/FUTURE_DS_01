"""
Task 1: Business Sales Performance Analytics — Data Cleaning & Exploratory Analysis
Future Interns | Data Science & Analytics Track (FUTURE_DS_01)

This script:
1. Loads the raw multi-sheet concatenated Superstore CSV (10,800 rows).
2. Splits it into three clean relational tables:
   - Orders (9,994 raw -> 9,993 deduplicated order line items)
   - Regional Managers (4 regions)
   - Returns (800 raw -> 296 unique returned Order IDs)
3. Performs documented data quality fixes (type casting, postal code imputation,
   deduplication, derived KPIs, return flag & regional manager enrichment).
4. Exports cleaned CSVs and a comprehensive JSON summary of all verified KPIs,
   trends, breakdowns, discount impact, shipping, returns, and statistical checks
   for use by the charting script, HTML dashboard, and executive report.
"""

from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
RAW_PATH = DATA_DIR / "superstore_raw.csv"


def main() -> None:
    # ------------------------------------------------------------------
    # 1. Load raw data (all columns as object first to inspect cleanly)
    # ------------------------------------------------------------------
    raw = pd.read_csv(RAW_PATH, dtype=str, keep_default_na=True)
    raw_row_count = len(raw)

    # Locate embedded sheet headers ('Person' and 'Returned')
    person_idx = raw.index[raw["Row ID"] == "Person"].tolist()
    returned_idx = raw.index[raw["Row ID"] == "Returned"].tolist()
    assert len(person_idx) == 1 and len(returned_idx) == 1, (
        f"Unexpected embedded header rows: person={person_idx}, returned={returned_idx}"
    )
    p_start = person_idx[0]
    r_start = returned_idx[0]

    # Split tables
    orders_raw = raw.iloc[:p_start].copy()
    people_raw = raw.iloc[p_start + 1 : r_start, :2].copy()
    returns_raw = raw.iloc[r_start + 1 :, :2].copy()

    people_raw.columns = ["Regional Manager", "Region"]
    returns_raw.columns = ["Returned", "Order ID"]

    people_clean = people_raw.dropna().drop_duplicates().reset_index(drop=True)
    returns_raw_count = len(returns_raw)
    returns_clean = returns_raw.dropna().drop_duplicates().reset_index(drop=True)

    # ------------------------------------------------------------------
    # 2. Clean Orders table
    # ------------------------------------------------------------------
    orders = orders_raw.copy()

    # Strip whitespace on string columns
    str_cols = orders.select_dtypes(include=["object", "string"]).columns
    for c in str_cols:
        orders[c] = orders[c].str.strip()

    # Cast data types
    orders["Row ID"] = orders["Row ID"].astype(int)
    orders["Order Date"] = pd.to_datetime(orders["Order Date"], format="%m/%d/%Y")
    orders["Ship Date"] = pd.to_datetime(orders["Ship Date"], format="%m/%d/%Y")
    orders["Sales"] = orders["Sales"].astype(float)
    orders["Quantity"] = orders["Quantity"].astype(int)
    orders["Discount"] = orders["Discount"].astype(float)
    orders["Profit"] = orders["Profit"].astype(float)

    # Record missing Postal Codes before imputation (Burlington, VT -> 05401)
    missing_postal_before = int(orders["Postal Code"].isna().sum())
    missing_postal_cities = (
        orders.loc[orders["Postal Code"].isna(), ["City", "State"]]
        .drop_duplicates()
        .to_dict(orient="records")
    )
    burlington_vt_mask = (
        orders["Postal Code"].isna()
        & (orders["City"] == "Burlington")
        & (orders["State"] == "Vermont")
    )
    orders.loc[burlington_vt_mask, "Postal Code"] = "05401"
    orders["Postal Code"] = (
        orders["Postal Code"].astype(float).astype(int).astype(str).str.zfill(5)
    )
    missing_postal_after = int(orders["Postal Code"].isna().sum())

    # Remove exact duplicate line item (ignoring Row ID)
    dup_mask = orders.drop(columns=["Row ID"]).duplicated(keep="first")
    duplicate_rows_removed = int(dup_mask.sum())
    duplicate_details = orders.loc[
        orders.drop(columns=["Row ID"]).duplicated(keep=False),
        ["Row ID", "Order ID", "Order Date", "Product ID", "Product Name", "Sales", "Quantity", "Discount", "Profit"],
    ].copy()
    duplicate_details["Order Date"] = duplicate_details["Order Date"].dt.strftime("%Y-%m-%d")
    orders = orders.loc[~dup_mask].copy()

    # Verify zero remaining nulls and valid dates
    assert int(orders.isna().sum().sum()) == 0, "Unexpected nulls remain in cleaned orders!"
    assert (orders["Ship Date"] >= orders["Order Date"]).all(), "Ship Date earlier than Order Date!"

    # Enrich with Regional Manager and Returned flag
    orders = orders.merge(people_clean, on="Region", how="left")
    returned_order_ids = set(returns_clean.loc[returns_clean["Returned"] == "Yes", "Order ID"])
    orders["Returned"] = orders["Order ID"].isin(returned_order_ids)

    # Check how many returned Order IDs actually match orders
    matched_returned_orders = int(orders.loc[orders["Returned"], "Order ID"].nunique())

    # Feature engineering (business KPIs & time dimensions)
    orders["Order Year"] = orders["Order Date"].dt.year
    orders["Order Quarter"] = "Q" + orders["Order Date"].dt.quarter.astype(str)
    orders["Order YearQuarter"] = orders["Order Year"].astype(str) + " " + orders["Order Quarter"]
    orders["Order Month Num"] = orders["Order Date"].dt.month
    orders["Order Month"] = orders["Order Date"].dt.strftime("%Y-%m")
    orders["Order Month Name"] = orders["Order Date"].dt.strftime("%b")
    orders["Order DayOfWeek"] = orders["Order Date"].dt.day_name()
    orders["Ship Days"] = (orders["Ship Date"] - orders["Order Date"]).dt.days
    orders["Profit Margin %"] = np.where(orders["Sales"] > 0, (orders["Profit"] / orders["Sales"]) * 100.0, 0.0)
    orders["Unit Price (After Disc)"] = orders["Sales"] / orders["Quantity"]
    orders["Gross Revenue (Est)"] = np.where(
        orders["Discount"] < 1.0, orders["Sales"] / (1.0 - orders["Discount"]), orders["Sales"]
    )
    orders["Discount Amount (Est)"] = orders["Gross Revenue (Est)"] - orders["Sales"]
    orders["Is Loss"] = orders["Profit"] < 0
    orders["Discount Bucket"] = pd.cut(
        orders["Discount"],
        bins=[-0.001, 0.0, 0.15, 0.25, 0.45, 1.0],
        labels=["0% (No Disc)", "10–15%", "20%", "30–40%", "50–80%"],
    ).astype(str)

    # Sort chronologically and save cleaned CSVs
    orders = orders.sort_values(["Order Date", "Order ID", "Row ID"]).reset_index(drop=True)
    orders.to_csv(DATA_DIR / "superstore_cleaned.csv", index=False)
    people_clean.to_csv(DATA_DIR / "regional_managers.csv", index=False)
    returns_clean.to_csv(DATA_DIR / "returns_cleaned.csv", index=False)

    # ------------------------------------------------------------------
    # 3. Compute Comprehensive Business Metrics
    # ------------------------------------------------------------------
    total_sales = float(orders["Sales"].sum())
    total_profit = float(orders["Profit"].sum())
    total_orders = int(orders["Order ID"].nunique())
    total_customers = int(orders["Customer ID"].nunique())
    total_products = int(orders["Product ID"].nunique())
    total_units = int(orders["Quantity"].sum())
    overall_margin = (total_profit / total_sales) * 100.0
    aov = total_sales / total_orders
    profit_per_order = total_profit / total_orders
    avg_discount = float(orders["Discount"].mean() * 100.0)
    avg_ship_days = float(orders["Ship Days"].mean())
    loss_rows = int(orders["Is Loss"].sum())
    loss_amount = float(orders.loc[orders["Is Loss"], "Profit"].sum())
    return_order_rate = (matched_returned_orders / total_orders) * 100.0
    returned_sales = float(orders.loc[orders["Returned"], "Sales"].sum())
    returned_profit = float(orders.loc[orders["Returned"], "Profit"].sum())
    repeat_customer_rate = float(
        (orders.groupby("Customer ID")["Order ID"].nunique() > 1).mean() * 100.0
    )

    # Revenue excluding returned orders (net view)
    net_sales_excl_returns = total_sales - returned_sales
    net_profit_excl_returns = total_profit - returned_profit

    # Yearly performance & YoY growth
    yearly = (
        orders.groupby("Order Year")
        .agg(
            sales=("Sales", "sum"),
            profit=("Profit", "sum"),
            orders=("Order ID", "nunique"),
            customers=("Customer ID", "nunique"),
            units=("Quantity", "sum"),
            avg_discount=("Discount", "mean"),
            loss_lines=("Is Loss", "sum"),
        )
        .reset_index()
    )
    yearly["margin_pct"] = yearly["profit"] / yearly["sales"] * 100.0
    yearly["aov"] = yearly["sales"] / yearly["orders"]
    yearly["yoy_sales_pct"] = yearly["sales"].pct_change() * 100.0
    yearly["yoy_profit_pct"] = yearly["profit"].pct_change() * 100.0
    yearly["avg_discount_pct"] = yearly["avg_discount"] * 100.0

    # CAGR (first full year to last full year)
    n_years = int(yearly["Order Year"].max() - yearly["Order Year"].min())
    sales_cagr = ((yearly["sales"].iloc[-1] / yearly["sales"].iloc[0]) ** (1 / n_years) - 1) * 100.0
    profit_cagr = ((yearly["profit"].iloc[-1] / yearly["profit"].iloc[0]) ** (1 / n_years) - 1) * 100.0

    # Monthly trend
    monthly = (
        orders.groupby("Order Month")
        .agg(
            sales=("Sales", "sum"),
            profit=("Profit", "sum"),
            orders=("Order ID", "nunique"),
            units=("Quantity", "sum"),
        )
        .reset_index()
    )
    monthly["margin_pct"] = monthly["profit"] / monthly["sales"] * 100.0

    # Seasonality by calendar month (avg across years + total)
    month_order = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    seasonality = (
        orders.groupby(["Order Month Num", "Order Month Name"])
        .agg(sales=("Sales", "sum"), profit=("Profit", "sum"), orders=("Order ID", "nunique"))
        .reset_index()
        .sort_values("Order Month Num")
    )
    seasonality["avg_monthly_sales"] = seasonality["sales"] / len(yearly)
    seasonality["avg_monthly_profit"] = seasonality["profit"] / len(yearly)
    seasonality["sales_share_pct"] = seasonality["sales"] / total_sales * 100.0

    # Quarterly breakdown
    quarterly = (
        orders.groupby(["Order Year", "Order Quarter"])
        .agg(sales=("Sales", "sum"), profit=("Profit", "sum"), orders=("Order ID", "nunique"))
        .reset_index()
    )
    quarterly["label"] = quarterly["Order Year"].astype(str) + " " + quarterly["Order Quarter"]
    quarterly["margin_pct"] = quarterly["profit"] / quarterly["sales"] * 100.0

    # Category summary
    category = (
        orders.groupby("Category")
        .agg(
            sales=("Sales", "sum"),
            profit=("Profit", "sum"),
            orders=("Order ID", "nunique"),
            units=("Quantity", "sum"),
            avg_discount=("Discount", "mean"),
            loss_lines=("Is Loss", "sum"),
            returned_orders=("Order ID", lambda s: s[orders.loc[s.index, "Returned"]].nunique()),
        )
        .reset_index()
        .sort_values("sales", ascending=False)
    )
    category["margin_pct"] = category["profit"] / category["sales"] * 100.0
    category["sales_share_pct"] = category["sales"] / total_sales * 100.0
    category["profit_share_pct"] = category["profit"] / total_profit * 100.0
    category["avg_discount_pct"] = category["avg_discount"] * 100.0
    category["return_rate_pct"] = category["returned_orders"] / category["orders"] * 100.0

    # Sub-Category summary
    subcategory = (
        orders.groupby(["Category", "Sub-Category"])
        .agg(
            sales=("Sales", "sum"),
            profit=("Profit", "sum"),
            orders=("Order ID", "nunique"),
            units=("Quantity", "sum"),
            avg_discount=("Discount", "mean"),
            loss_lines=("Is Loss", "sum"),
            lines=("Row ID", "count"),
        )
        .reset_index()
        .sort_values("sales", ascending=False)
    )
    subcategory["margin_pct"] = subcategory["profit"] / subcategory["sales"] * 100.0
    subcategory["avg_discount_pct"] = subcategory["avg_discount"] * 100.0
    subcategory["loss_rate_pct"] = subcategory["loss_lines"] / subcategory["lines"] * 100.0

    # Region summary (with Regional Manager & Return Rate)
    region = (
        orders.groupby(["Region", "Regional Manager"])
        .agg(
            sales=("Sales", "sum"),
            profit=("Profit", "sum"),
            orders=("Order ID", "nunique"),
            customers=("Customer ID", "nunique"),
            units=("Quantity", "sum"),
            avg_discount=("Discount", "mean"),
            loss_lines=("Is Loss", "sum"),
            returned_orders=("Order ID", lambda s: s[orders.loc[s.index, "Returned"]].nunique()),
            returned_sales=("Sales", lambda s: s[orders.loc[s.index, "Returned"]].sum()),
        )
        .reset_index()
        .sort_values("sales", ascending=False)
    )
    region["margin_pct"] = region["profit"] / region["sales"] * 100.0
    region["sales_share_pct"] = region["sales"] / total_sales * 100.0
    region["profit_share_pct"] = region["profit"] / total_profit * 100.0
    region["avg_discount_pct"] = region["avg_discount"] * 100.0
    region["return_rate_pct"] = region["returned_orders"] / region["orders"] * 100.0

    # Region x Category matrix
    region_cat = (
        orders.groupby(["Region", "Category"])
        .agg(sales=("Sales", "sum"), profit=("Profit", "sum"), avg_discount=("Discount", "mean"))
        .reset_index()
    )
    region_cat["margin_pct"] = region_cat["profit"] / region_cat["sales"] * 100.0
    region_cat["avg_discount_pct"] = region_cat["avg_discount"] * 100.0

    # Segment summary
    segment = (
        orders.groupby("Segment")
        .agg(
            sales=("Sales", "sum"),
            profit=("Profit", "sum"),
            orders=("Order ID", "nunique"),
            customers=("Customer ID", "nunique"),
            avg_discount=("Discount", "mean"),
        )
        .reset_index()
        .sort_values("sales", ascending=False)
    )
    segment["margin_pct"] = segment["profit"] / segment["sales"] * 100.0
    segment["sales_share_pct"] = segment["sales"] / total_sales * 100.0
    segment["aov"] = segment["sales"] / segment["orders"]

    # Ship Mode summary
    ship_mode = (
        orders.groupby("Ship Mode")
        .agg(
            sales=("Sales", "sum"),
            profit=("Profit", "sum"),
            orders=("Order ID", "nunique"),
            avg_ship_days=("Ship Days", "mean"),
            returned_orders=("Order ID", lambda s: s[orders.loc[s.index, "Returned"]].nunique()),
        )
        .reset_index()
        .sort_values("sales", ascending=False)
    )
    ship_mode["margin_pct"] = ship_mode["profit"] / ship_mode["sales"] * 100.0
    ship_mode["order_share_pct"] = ship_mode["orders"] / total_orders * 100.0
    ship_mode["return_rate_pct"] = ship_mode["returned_orders"] / ship_mode["orders"] * 100.0

    # State summary (all states, top & bottom)
    states = (
        orders.groupby(["State", "Region"])
        .agg(
            sales=("Sales", "sum"),
            profit=("Profit", "sum"),
            orders=("Order ID", "nunique"),
            customers=("Customer ID", "nunique"),
            avg_discount=("Discount", "mean"),
        )
        .reset_index()
        .sort_values("sales", ascending=False)
    )
    states["margin_pct"] = states["profit"] / states["sales"] * 100.0
    states["avg_discount_pct"] = states["avg_discount"] * 100.0

    # Top & Bottom Products
    products = (
        orders.groupby(["Product Name", "Category", "Sub-Category"])
        .agg(
            sales=("Sales", "sum"),
            profit=("Profit", "sum"),
            units=("Quantity", "sum"),
            orders=("Order ID", "nunique"),
            avg_discount=("Discount", "mean"),
        )
        .reset_index()
    )
    products["margin_pct"] = products["profit"] / products["sales"] * 100.0
    products["avg_discount_pct"] = products["avg_discount"] * 100.0

    top10_prod_sales = products.sort_values("sales", ascending=False).head(10)
    top10_prod_profit = products.sort_values("profit", ascending=False).head(10)
    bottom10_prod_profit = products.sort_values("profit", ascending=True).head(10)

    # Top 10 Customers
    customers = (
        orders.groupby(["Customer ID", "Customer Name", "Segment"])
        .agg(sales=("Sales", "sum"), profit=("Profit", "sum"), orders=("Order ID", "nunique"), units=("Quantity", "sum"))
        .reset_index()
        .sort_values("sales", ascending=False)
    )
    customers["margin_pct"] = customers["profit"] / customers["sales"] * 100.0

    # Discount bucket impact
    bucket_order = ["0% (No Disc)", "10–15%", "20%", "30–40%", "50–80%"]
    discount_buckets = (
        orders.groupby("Discount Bucket")
        .agg(
            lines=("Row ID", "count"),
            sales=("Sales", "sum"),
            profit=("Profit", "sum"),
            units=("Quantity", "sum"),
            loss_lines=("Is Loss", "sum"),
        )
        .reindex(bucket_order)
        .reset_index()
    )
    discount_buckets["margin_pct"] = discount_buckets["profit"] / discount_buckets["sales"] * 100.0
    discount_buckets["loss_rate_pct"] = discount_buckets["loss_lines"] / discount_buckets["lines"] * 100.0

    # Pareto / concentration metrics
    prod_sorted = products.sort_values("sales", ascending=False).reset_index(drop=True)
    prod_sorted["cum_sales_pct"] = prod_sorted["sales"].cumsum() / total_sales * 100.0
    top20pct_prod_count = int(np.ceil(len(prod_sorted) * 0.20))
    top20pct_prod_sales_share = float(prod_sorted.head(top20pct_prod_count)["sales"].sum() / total_sales * 100.0)

    cust_sorted = customers.sort_values("sales", ascending=False).reset_index(drop=True)
    top20pct_cust_count = int(np.ceil(len(cust_sorted) * 0.20))
    top20pct_cust_sales_share = float(cust_sorted.head(top20pct_cust_count)["sales"].sum() / total_sales * 100.0)

    # Discount vs Profit correlation
    disc_profit_corr = float(orders["Discount"].corr(orders["Profit"]))
    disc_margin_corr = float(orders["Discount"].corr(orders["Profit Margin %"]))

    # Save JSON summary (used for charts, dashboard & report verification)
    summary = {
        "data_quality": {
            "raw_total_rows": raw_row_count,
            "raw_orders_rows": len(orders_raw),
            "raw_people_rows": len(people_clean),
            "raw_returns_rows": returns_raw_count,
            "unique_returned_order_ids": len(returns_clean),
            "matched_returned_orders_in_sales": matched_returned_orders,
            "missing_postal_before": missing_postal_before,
            "missing_postal_cities": missing_postal_cities,
            "imputed_postal_value": "05401",
            "missing_postal_after": missing_postal_after,
            "duplicate_rows_removed": duplicate_rows_removed,
            "duplicate_details": duplicate_details.to_dict(orient="records"),
            "clean_orders_rows": len(orders),
            "date_min": orders["Order Date"].min().strftime("%Y-%m-%d"),
            "date_max": orders["Order Date"].max().strftime("%Y-%m-%d"),
        },
        "kpis": {
            "total_sales": round(total_sales, 2),
            "total_profit": round(total_profit, 2),
            "overall_margin_pct": round(overall_margin, 2),
            "total_orders": total_orders,
            "total_line_items": len(orders),
            "total_customers": total_customers,
            "total_products": total_products,
            "total_units": total_units,
            "aov": round(aov, 2),
            "profit_per_order": round(profit_per_order, 2),
            "avg_discount_pct": round(avg_discount, 2),
            "avg_ship_days": round(avg_ship_days, 2),
            "loss_making_lines": loss_rows,
            "loss_making_line_pct": round(loss_rows / len(orders) * 100.0, 2),
            "total_loss_amount": round(loss_amount, 2),
            "return_order_rate_pct": round(return_order_rate, 2),
            "returned_sales": round(returned_sales, 2),
            "returned_profit": round(returned_profit, 2),
            "net_sales_excl_returns": round(net_sales_excl_returns, 2),
            "net_profit_excl_returns": round(net_profit_excl_returns, 2),
            "repeat_customer_rate_pct": round(repeat_customer_rate, 2),
            "sales_cagr_pct": round(sales_cagr, 2),
            "profit_cagr_pct": round(profit_cagr, 2),
            "disc_profit_corr": round(disc_profit_corr, 3),
            "disc_margin_corr": round(disc_margin_corr, 3),
            "top20pct_prod_sales_share_pct": round(top20pct_prod_sales_share, 2),
            "top20pct_prod_count": top20pct_prod_count,
            "top20pct_cust_sales_share_pct": round(top20pct_cust_sales_share, 2),
            "top20pct_cust_count": top20pct_cust_count,
            "unique_product_names": int(len(products)),
        },
        "yearly": yearly.round(2).to_dict(orient="records"),
        "monthly": monthly.round(2).to_dict(orient="records"),
        "quarterly": quarterly.round(2).to_dict(orient="records"),
        "seasonality": seasonality.round(2).to_dict(orient="records"),
        "category": category.round(2).to_dict(orient="records"),
        "subcategory": subcategory.round(2).to_dict(orient="records"),
        "region": region.round(2).to_dict(orient="records"),
        "region_category": region_cat.round(2).to_dict(orient="records"),
        "segment": segment.round(2).to_dict(orient="records"),
        "ship_mode": ship_mode.round(2).to_dict(orient="records"),
        "states": states.round(2).to_dict(orient="records"),
        "top10_products_sales": top10_prod_sales.round(2).to_dict(orient="records"),
        "top10_products_profit": top10_prod_profit.round(2).to_dict(orient="records"),
        "bottom10_products_profit": bottom10_prod_profit.round(2).to_dict(orient="records"),
        "top10_customers": customers.head(10).round(2).to_dict(orient="records"),
        "discount_buckets": discount_buckets.round(2).to_dict(orient="records"),
    }

    with open(DATA_DIR / "analysis_summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    # Print executive console readout
    print("=" * 72)
    print("FUTURE_DS_01 — DATA CLEANING & KPI SUMMARY")
    print("=" * 72)
    print(f"Raw CSV rows       : {raw_row_count:,} (Orders={len(orders_raw):,}, People={len(people_clean)}, Returns={returns_raw_count:,})")
    print(f"Clean order lines  : {len(orders):,} (removed {duplicate_rows_removed} exact duplicate; imputed {missing_postal_before} VT postal codes)")
    print(f"Date range         : {summary['data_quality']['date_min']} to {summary['data_quality']['date_max']}")
    print(f"Total Sales        : ${total_sales:,.2f} (Net excl. returns: ${net_sales_excl_returns:,.2f})")
    print(f"Total Profit       : ${total_profit:,.2f} (Margin: {overall_margin:.2f}%)")
    print(f"Orders / Customers : {total_orders:,} orders | {total_customers:,} customers | Repeat rate: {repeat_customer_rate:.1f}%")
    print(f"AOV / Profit/Order : ${aov:,.2f} | ${profit_per_order:,.2f}")
    print(f"Sales / Profit CAGR: {sales_cagr:.2f}% | {profit_cagr:.2f}% ({n_years}-year span)")
    print(f"Returns            : {matched_returned_orders} orders ({return_order_rate:.2f}%) | ${returned_sales:,.2f} sales")
    print(f"Loss-making lines  : {loss_rows:,} ({loss_rows/len(orders)*100:.1f}%) | Total loss: ${loss_amount:,.2f}")
    print(f"Pareto (Top 20%)   : Products={top20pct_prod_sales_share:.1f}% | Customers={top20pct_cust_sales_share:.1f}%")
    print(f"Disc-Margin Corr   : r = {disc_margin_corr:.3f} (Disc-Profit r = {disc_profit_corr:.3f})")
    print("\n--- YEARLY ---")
    print(yearly[["Order Year", "sales", "yoy_sales_pct", "profit", "yoy_profit_pct", "margin_pct", "orders"]].round(2).to_string(index=False))
    print("\n--- CATEGORY ---")
    print(category[["Category", "sales", "sales_share_pct", "profit", "profit_share_pct", "margin_pct", "avg_discount_pct", "return_rate_pct"]].round(2).to_string(index=False))
    print("\n--- REGION ---")
    print(region[["Region", "Regional Manager", "sales", "profit", "margin_pct", "avg_discount_pct", "return_rate_pct"]].round(2).to_string(index=False))
    print("\n--- SUB-CATEGORY (sorted by Profit) ---")
    print(subcategory.sort_values("profit", ascending=False)[["Sub-Category", "Category", "sales", "profit", "margin_pct", "avg_discount_pct", "loss_rate_pct"]].round(2).to_string(index=False))
    print("\n--- DISCOUNT BUCKETS ---")
    print(discount_buckets[["Discount Bucket", "lines", "sales", "profit", "margin_pct", "loss_rate_pct"]].round(2).to_string(index=False))
    print("\n--- SEGMENT ---")
    print(segment[["Segment", "sales", "sales_share_pct", "profit", "margin_pct", "aov"]].round(2).to_string(index=False))
    print("\n--- SHIP MODE ---")
    print(ship_mode[["Ship Mode", "orders", "order_share_pct", "avg_ship_days", "margin_pct", "return_rate_pct"]].round(2).to_string(index=False))
    print("\n--- TOP 5 STATES (Profit) & BOTTOM 5 STATES (Profit) ---")
    print("TOP 5:")
    print(states.sort_values("profit", ascending=False).head(5)[["State", "Region", "sales", "profit", "margin_pct", "avg_discount_pct"]].round(2).to_string(index=False))
    print("BOTTOM 5:")
    print(states.sort_values("profit", ascending=True).head(5)[["State", "Region", "sales", "profit", "margin_pct", "avg_discount_pct"]].round(2).to_string(index=False))
    print("\n--- TOP 5 PRODUCTS (Sales) ---")
    print(top10_prod_sales.head(5)[["Product Name", "Sub-Category", "sales", "profit", "margin_pct"]].round(2).to_string(index=False))
    print("\n--- BOTTOM 5 PRODUCTS (Profit) ---")
    print(bottom10_prod_profit.head(5)[["Product Name", "Sub-Category", "sales", "profit", "avg_discount_pct"]].round(2).to_string(index=False))


if __name__ == "__main__":
    main()
