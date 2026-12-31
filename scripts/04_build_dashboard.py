"""
Build the interactive client-ready Executive Sales Dashboard (dashboard/index.html).
Embeds real, compact pre-aggregated data directly from superstore_cleaned.csv so
every filter (Year, Region, Category, Segment) recalculates KPIs, charts, tables,
and the Discount-Cap What-If Simulator instantaneously in the browser.
"""

from __future__ import annotations

import json
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
DASH_DIR = ROOT / "dashboard"
DASH_DIR.mkdir(exist_ok=True)


def main() -> None:
    df = pd.read_csv(DATA_DIR / "superstore_cleaned.csv")
    with open(DATA_DIR / "analysis_summary.json", "r", encoding="utf-8") as f:
        summary = json.load(f)

    # Compact row-level cube for instant client-side cross-filtering
    # Group by (Year, Month, Region, Category, Sub-Category, Segment, State, Returned, DiscountBucketExact)
    # Wait: even 9,993 rows as compact arrays is tiny (~350 KB) — let's compress keys into integer indices
    # so ALL 9,993 order lines live directly in JS and every metric (including EXACT unique orders,
    # unique customers, exact discount-cap simulation, and exact return rate!) is 100% EXACT under ANY filter!
    years = sorted(df["Order Year"].unique().tolist())
    months = sorted(df["Order Month"].unique().tolist())
    regions = sorted(df["Region"].unique().tolist())
    managers = dict(df[["Region", "Regional Manager"]].drop_duplicates().values)
    cats = sorted(df["Category"].unique().tolist())
    subcats = sorted(df["Sub-Category"].unique().tolist())
    segs = sorted(df["Segment"].unique().tolist())
    states = sorted(df["State"].unique().tolist())
    order_ids = sorted(df["Order ID"].unique().tolist())
    cust_ids = sorted(df["Customer ID"].unique().tolist())
    prods = sorted(df["Product Name"].unique().tolist())

    ym = {v: i for i, v in enumerate(years)}
    mm = {v: i for i, v in enumerate(months)}
    rm = {v: i for i, v in enumerate(regions)}
    cm = {v: i for i, v in enumerate(cats)}
    scm = {v: i for i, v in enumerate(subcats)}
    sgm = {v: i for i, v in enumerate(segs)}
    stm = {v: i for i, v in enumerate(states)}
    om = {v: i for i, v in enumerate(order_ids)}
    cum = {v: i for i, v in enumerate(cust_ids)}
    pm = {v: i for i, v in enumerate(prods)}

    # Each row: [yr, mo, reg, cat, subcat, seg, state, orderIdx, custIdx, prodIdx, sales, profit, qty, discPct, returned(0/1)]
    rows = [
        [
            ym[int(yr)],
            mm[mo],
            rm[reg],
            cm[cat],
            scm[sc],
            sgm[seg],
            stm[st],
            om[oid],
            cum[cid],
            pm[pn],
            round(float(sa), 2),
            round(float(pr), 2),
            int(q),
            round(float(d) * 100.0, 1),
            1 if ret else 0,
        ]
        for yr, mo, reg, cat, sc, seg, st, oid, cid, pn, sa, pr, q, d, ret in zip(
            df["Order Year"],
            df["Order Month"],
            df["Region"],
            df["Category"],
            df["Sub-Category"],
            df["Segment"],
            df["State"],
            df["Order ID"],
            df["Customer ID"],
            df["Product Name"],
            df["Sales"],
            df["Profit"],
            df["Quantity"],
            df["Discount"],
            df["Returned"],
        )
    ]

    payload = {
        "years": years,
        "months": months,
        "regions": regions,
        "managers": managers,
        "cats": cats,
        "subcats": subcats,
        "segs": segs,
        "states": states,
        "prods": prods,
        "rows": rows,
        "dq": summary["data_quality"],
        "west_returns_by_year": summary["deep_dive"]["west_returns_by_year"],
        "west_returns_by_cat": summary["deep_dive"]["west_returns_by_category"],
    }

    data_json = json.dumps(payload, separators=(",", ":"))

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Superstore Sales Performance Dashboard | FUTURE_DS_01</title>
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet" />
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.3/dist/chart.umd.min.js"></script>
<style>
  :root {{
    --bg: #F1F5F9;
    --surface: #FFFFFF;
    --surface-alt: #F8FAFC;
    --border: #E2E8F0;
    --text: #0F172A;
    --muted: #64748B;
    --navy: #1E3A5F;
    --blue: #2563EB;
    --teal: #0D9488;
    --teal-soft: #CCFBF1;
    --amber: #D97706;
    --amber-soft: #FEF3C7;
    --coral: #DC2626;
    --coral-soft: #FEE2E2;
    --shadow: 0 1px 3px rgba(15, 23, 42, 0.06), 0 1px 2px rgba(15, 23, 42, 0.04);
    --shadow-md: 0 4px 12px rgba(15, 23, 42, 0.08);
    --radius: 12px;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    background: var(--bg);
    color: var(--text);
    line-height: 1.5;
    -webkit-font-smoothing: antialiased;
  }}
  /* Top Header */
  .header {{
    background: linear-gradient(135deg, #0F172A 0%, #1E3A5F 100%);
    color: #FFFFFF;
    padding: 18px 28px;
    position: sticky;
    top: 0;
    z-index: 40;
    box-shadow: 0 4px 16px rgba(15, 23, 42, 0.18);
  }}
  .header-inner {{
    max-width: 1400px;
    margin: 0 auto;
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 14px;
  }}
  .brand-title {{
    display: flex;
    align-items: center;
    gap: 12px;
  }}
  .brand-badge {{
    background: var(--teal);
    color: #fff;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.06em;
    padding: 4px 9px;
    border-radius: 6px;
    text-transform: uppercase;
  }}
  .brand-title h1 {{
    font-size: 19px;
    font-weight: 700;
    letter-spacing: -0.02em;
  }}
  .brand-sub {{
    font-size: 12.5px;
    color: #CBD5E1;
    margin-top: 2px;
  }}
  .filters {{
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 8px;
  }}
  .filter-group {{
    display: flex;
    flex-direction: column;
    gap: 2px;
  }}
  .filter-group label {{
    font-size: 10px;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: #94A3B8;
    font-weight: 600;
  }}
  .filter-group select {{
    background: rgba(255,255,255,0.12);
    color: #FFFFFF;
    border: 1px solid rgba(255,255,255,0.22);
    border-radius: 7px;
    padding: 6px 10px;
    font-size: 12.5px;
    font-family: inherit;
    font-weight: 500;
    cursor: pointer;
    min-width: 118px;
    outline: none;
  }}
  .filter-group select option {{ color: var(--text); background: #FFFFFF; }}
  .btn-reset {{
    margin-top: 14px;
    background: rgba(255,255,255,0.1);
    color: #E2E8F0;
    border: 1px solid rgba(255,255,255,0.24);
    border-radius: 7px;
    padding: 6px 12px;
    font-size: 12px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.15s;
  }}
  .btn-reset:hover {{ background: rgba(255,255,255,0.22); color: #fff; }}

  /* Navigation Tabs */
  .tabs-wrap {{
    background: var(--surface);
    border-bottom: 1px solid var(--border);
  }}
  .tabs {{
    max-width: 1400px;
    margin: 0 auto;
    padding: 0 28px;
    display: flex;
    gap: 4px;
    overflow-x: auto;
  }}
  .tab-btn {{
    background: transparent;
    border: none;
    border-bottom: 3px solid transparent;
    padding: 13px 16px;
    font-size: 13.5px;
    font-weight: 600;
    color: var(--muted);
    cursor: pointer;
    white-space: nowrap;
    transition: all 0.15s;
  }}
  .tab-btn:hover {{ color: var(--navy); }}
  .tab-btn.active {{ color: var(--navy); border-bottom-color: var(--teal); }}

  /* Main container */
  .container {{
    max-width: 1400px;
    margin: 22px auto 40px;
    padding: 0 28px;
  }}
  .filter-status {{
    font-size: 12.5px;
    color: var(--muted);
    margin-bottom: 14px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 8px;
  }}
  .pill {{
    display: inline-block;
    padding: 2px 9px;
    border-radius: 999px;
    font-size: 11.5px;
    font-weight: 600;
  }}
  .pill-teal {{ background: var(--teal-soft); color: #0F766E; }}
  .pill-amber {{ background: var(--amber-soft); color: #B45309; }}
  .pill-coral {{ background: var(--coral-soft); color: #B91C1C; }}
  .pill-slate {{ background: #E2E8F0; color: #334155; }}

  /* KPI Grid */
  .kpi-grid {{
    display: grid;
    grid-template-columns: repeat(6, 1fr);
    gap: 14px;
    margin-bottom: 20px;
  }}
  @media (max-width: 1200px) {{ .kpi-grid {{ grid-template-columns: repeat(3, 1fr); }} }}
  @media (max-width: 680px) {{ .kpi-grid {{ grid-template-columns: repeat(2, 1fr); }} }}
  .kpi-card {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 15px 16px;
    box-shadow: var(--shadow);
    position: relative;
    overflow: hidden;
  }}
  .kpi-card::before {{
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 3px;
    background: var(--navy);
  }}
  .kpi-card.teal::before {{ background: var(--teal); }}
  .kpi-card.amber::before {{ background: var(--amber); }}
  .kpi-card.coral::before {{ background: var(--coral); }}
  .kpi-card.blue::before {{ background: var(--blue); }}
  .kpi-label {{
    font-size: 11px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: var(--muted);
  }}
  .kpi-value {{
    font-size: 24px;
    font-weight: 800;
    color: var(--text);
    margin: 5px 0 3px;
    letter-spacing: -0.02em;
    font-variant-numeric: tabular-nums;
  }}
  .kpi-sub {{
    font-size: 11.5px;
    color: var(--muted);
    font-weight: 500;
  }}

  /* Charts & Cards */
  .grid-2 {{
    display: grid;
    grid-template-columns: 1.55fr 1fr;
    gap: 16px;
    margin-bottom: 16px;
  }}
  .grid-equal {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 16px;
    margin-bottom: 16px;
  }}
  .grid-3 {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 16px;
    margin-bottom: 16px;
  }}
  @media (max-width: 1024px) {{
    .grid-2, .grid-equal, .grid-3 {{ grid-template-columns: 1fr; }}
  }}
  .card {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 18px 20px;
    box-shadow: var(--shadow);
  }}
  .card-header {{
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 10px;
    margin-bottom: 14px;
  }}
  .card-title {{
    font-size: 14.5px;
    font-weight: 700;
    color: var(--text);
  }}
  .card-sub {{
    font-size: 12px;
    color: var(--muted);
    margin-top: 2px;
  }}
  .chart-box {{
    position: relative;
    height: 290px;
    width: 100%;
  }}
  .chart-box.tall {{ height: 340px; }}
  .chart-box.short {{ height: 240px; }}

  /* Tables */
  .table-controls {{
    display: flex;
    gap: 10px;
    margin-bottom: 12px;
    flex-wrap: wrap;
    align-items: center;
  }}
  .search-input {{
    border: 1px solid var(--border);
    border-radius: 7px;
    padding: 7px 11px;
    font-size: 12.5px;
    font-family: inherit;
    min-width: 220px;
    outline: none;
  }}
  .search-input:focus {{ border-color: var(--blue); }}
  .table-wrap {{
    overflow-x: auto;
    max-height: 410px;
    overflow-y: auto;
    border: 1px solid var(--border);
    border-radius: 8px;
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 12.5px;
  }}
  th {{
    background: var(--surface-alt);
    color: var(--muted);
    font-weight: 700;
    text-transform: uppercase;
    font-size: 10.5px;
    letter-spacing: 0.04em;
    padding: 10px 12px;
    text-align: left;
    position: sticky;
    top: 0;
    cursor: pointer;
    user-select: none;
    border-bottom: 1px solid var(--border);
    white-space: nowrap;
  }}
  th.num, td.num {{ text-align: right; font-variant-numeric: tabular-nums; }}
  td {{
    padding: 9px 12px;
    border-bottom: 1px solid #F1F5F9;
    color: var(--text);
  }}
  tr:hover td {{ background: #F8FAFC; }}
  .pos {{ color: #0F766E; font-weight: 600; }}
  .neg {{ color: #DC2626; font-weight: 700; }}
  .warn {{ color: #B45309; font-weight: 600; }}

  /* Simulator */
  .sim-controls {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 20px;
    background: var(--surface-alt);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 16px 20px;
    margin-bottom: 18px;
  }}
  @media (max-width: 760px) {{ .sim-controls {{ grid-template-columns: 1fr; }} }}
  .slider-label {{
    display: flex;
    justify-content: space-between;
    font-size: 13px;
    font-weight: 600;
    margin-bottom: 6px;
  }}
  .slider-val {{ color: var(--teal); font-weight: 800; }}
  input[type=range] {{
    width: 100%;
    accent-color: var(--teal);
    cursor: pointer;
  }}
  .sim-kpi-row {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 14px;
    margin-bottom: 16px;
  }}
  @media (max-width: 820px) {{ .sim-kpi-row {{ grid-template-columns: repeat(2, 1fr); }} }}

  /* Insights & Recommendations */
  .insight-card {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-left: 4px solid var(--navy);
    border-radius: 10px;
    padding: 16px 18px;
    box-shadow: var(--shadow);
  }}
  .insight-card.coral {{ border-left-color: var(--coral); }}
  .insight-card.teal {{ border-left-color: var(--teal); }}
  .insight-card.amber {{ border-left-color: var(--amber); }}
  .insight-card h3 {{ font-size: 14px; font-weight: 700; margin-bottom: 6px; }}
  .insight-card p {{ font-size: 13px; color: #334155; }}
  .rec-meta {{
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
    margin-top: 10px;
  }}

  /* Sections */
  .tab-panel {{ display: none; }}
  .tab-panel.active {{ display: block; }}

  /* Footer */
  .footer {{
    text-align: center;
    padding: 20px 28px 30px;
    font-size: 12px;
    color: var(--muted);
    border-top: 1px solid var(--border);
    background: var(--surface);
  }}
  .callout-note {{
    background: #EFF6FF;
    border: 1px solid #BFDBFE;
    color: #1E3A8A;
    border-radius: 8px;
    padding: 11px 14px;
    font-size: 12.5px;
    margin-bottom: 16px;
  }}
</style>
</head>
<body>

<header class="header">
  <div class="header-inner">
    <div>
      <div class="brand-title">
        <span class="brand-badge">FUTURE_DS_01</span>
        <h1>Superstore Executive Sales Dashboard</h1>
      </div>
      <div class="brand-sub">Business Sales Performance Analytics · Sample Superstore Dataset (2015–2018 · n = 9,993 cleaned order lines)</div>
    </div>
    <div class="filters">
      <div class="filter-group">
        <label for="fYear">Year</label>
        <select id="fYear"><option value="ALL">All Years</option></select>
      </div>
      <div class="filter-group">
        <label for="fRegion">Region</label>
        <select id="fRegion"><option value="ALL">All Regions</option></select>
      </div>
      <div class="filter-group">
        <label for="fCat">Category</label>
        <select id="fCat"><option value="ALL">All Categories</option></select>
      </div>
      <div class="filter-group">
        <label for="fSeg">Segment</label>
        <select id="fSeg"><option value="ALL">All Segments</option></select>
      </div>
      <button class="btn-reset" id="btnReset">Reset Filters</button>
    </div>
  </div>
</header>

<div class="tabs-wrap">
  <nav class="tabs">
    <button class="tab-btn active" data-tab="overview">Executive Overview</button>
    <button class="tab-btn" data-tab="products">Products &amp; Margins</button>
    <button class="tab-btn" data-tab="regional">Regional &amp; Returns</button>
    <button class="tab-btn" data-tab="simulator">Discount-Cap Simulator</button>
    <button class="tab-btn" data-tab="insights">Insights &amp; Action Plan</button>
  </nav>
</div>

<main class="container">
  <div class="filter-status">
    <div id="sliceSummary">Showing all <strong>9,993</strong> order lines across <strong>2015–2018</strong>.</div>
    <div><span class="pill pill-teal">Interactive Cross-Filtered · Exact Line-Level Data</span></div>
  </div>

  <!-- Live KPI Strip -->
  <section class="kpi-grid">
    <div class="kpi-card">
      <div class="kpi-label">Total Revenue</div>
      <div class="kpi-value" id="kSales">$0</div>
      <div class="kpi-sub" id="kSalesSub">Net excl. returns: $0</div>
    </div>
    <div class="kpi-card teal">
      <div class="kpi-label">Total Profit</div>
      <div class="kpi-value" id="kProfit">$0</div>
      <div class="kpi-sub" id="kMarginSub">Margin: 0.0%</div>
    </div>
    <div class="kpi-card blue">
      <div class="kpi-label">Total Orders</div>
      <div class="kpi-value" id="kOrders">0</div>
      <div class="kpi-sub" id="kAovSub">AOV: $0</div>
    </div>
    <div class="kpi-card amber">
      <div class="kpi-label">Avg Discount</div>
      <div class="kpi-value" id="kDisc">0.0%</div>
      <div class="kpi-sub" id="kLossSub">Loss lines: 0%</div>
    </div>
    <div class="kpi-card coral">
      <div class="kpi-label">Return Rate</div>
      <div class="kpi-value" id="kRetRate">0.0%</div>
      <div class="kpi-sub" id="kRetSalesSub">Returned: $0</div>
    </div>
    <div class="kpi-card">
      <div class="kpi-label">Customers / Units</div>
      <div class="kpi-value" id="kCust">0</div>
      <div class="kpi-sub" id="kUnitsSub">Units sold: 0</div>
    </div>
  </section>

  <!-- TAB 1: EXECUTIVE OVERVIEW -->
  <section class="tab-panel active" id="tab-overview">
    <div class="grid-2">
      <div class="card">
        <div class="card-header">
          <div>
            <div class="card-title">Monthly Revenue &amp; Profit Trend</div>
            <div class="card-sub">Strong Q4 seasonal surge — Sep–Dec accounts for over half of annual sales</div>
          </div>
          <span class="pill pill-slate">Time Series</span>
        </div>
        <div class="chart-box"><canvas id="cMonthly"></canvas></div>
      </div>
      <div class="card">
        <div class="card-header">
          <div>
            <div class="card-title">Revenue vs. Profit Share by Category</div>
            <div class="card-sub">Furniture generates high volume but thin margin vs. Tech &amp; Office</div>
          </div>
          <span class="pill pill-amber">Margin Trap</span>
        </div>
        <div class="chart-box"><canvas id="cCatShare"></canvas></div>
      </div>
    </div>

    <div class="grid-equal">
      <div class="card">
        <div class="card-header">
          <div>
            <div class="card-title">The Discount Cliff: Profit by Discount Tier</div>
            <div class="card-sub">Orders discounted ≥30% turn sharply unprofitable</div>
          </div>
          <span class="pill pill-coral">Headline Finding</span>
        </div>
        <div class="chart-box"><canvas id="cDiscBucket"></canvas></div>
      </div>
      <div class="card">
        <div class="card-header">
          <div>
            <div class="card-title">Regional Revenue, Profit &amp; Margin %</div>
            <div class="card-sub">Compare performance across all four regional managers</div>
          </div>
          <span class="pill pill-teal">Geography</span>
        </div>
        <div class="chart-box"><canvas id="cRegion"></canvas></div>
      </div>
    </div>
  </section>

  <!-- TAB 2: PRODUCTS & MARGINS -->
  <section class="tab-panel" id="tab-products">
    <div class="grid-equal">
      <div class="card">
        <div class="card-header">
          <div>
            <div class="card-title">Top 10 Products by Revenue</div>
            <div class="card-sub">Teal = profitable, Coral = negative margin despite high sales</div>
          </div>
        </div>
        <div class="chart-box tall"><canvas id="cTopProds"></canvas></div>
      </div>
      <div class="card">
        <div class="card-header">
          <div>
            <div class="card-title">Bottom 10 Profit-Draining Products</div>
            <div class="card-sub">Largest cumulative losses in the current filter slice</div>
          </div>
        </div>
        <div class="chart-box tall"><canvas id="cBotProds"></canvas></div>
      </div>
    </div>

    <div class="card">
      <div class="card-header">
        <div>
          <div class="card-title">Sub-Category Performance Scorecard (All 17)</div>
          <div class="card-sub">Click any column header to sort; identify margin leaders and loss-makers</div>
        </div>
        <input class="search-input" id="subSearch" placeholder="Search sub-category…" />
      </div>
      <div class="table-wrap">
        <table id="tSubCat">
          <thead>
            <tr>
              <th data-col="subcat">Sub-Category</th>
              <th data-col="cat">Category</th>
              <th class="num" data-col="sales">Revenue</th>
              <th class="num" data-col="profit">Profit</th>
              <th class="num" data-col="margin">Margin %</th>
              <th class="num" data-col="units">Units</th>
              <th class="num" data-col="avgDisc">Avg Disc %</th>
              <th class="num" data-col="lossRate">Loss Lines %</th>
            </tr>
          </thead>
          <tbody></tbody>
        </table>
      </div>
    </div>
  </section>

  <!-- TAB 3: REGIONAL & RETURNS -->
  <section class="tab-panel" id="tab-regional">
    <div class="grid-equal">
      <div class="card">
        <div class="card-header">
          <div>
            <div class="card-title">Discount Drag vs. Order Return Rate by Region</div>
            <div class="card-sub">Central suffers highest discount; West suffers 4× higher return rate</div>
          </div>
        </div>
        <div class="chart-box"><canvas id="cRegDiag"></canvas></div>
      </div>
      <div class="card">
        <div class="card-header">
          <div>
            <div class="card-title">West Region Return Rate Escalation (2015–2018)</div>
            <div class="card-sub">Full-dataset audit: West returns rose every single year from 9.6% to 13.2%</div>
          </div>
          <span class="pill pill-coral">Action Needed</span>
        </div>
        <div class="chart-box"><canvas id="cWestRet"></canvas></div>
      </div>
    </div>

    <div class="card" style="margin-bottom:16px;">
      <div class="card-header">
        <div>
          <div class="card-title">Regional Manager Scorecard</div>
          <div class="card-sub">Linked from the embedded People sheet in the raw Superstore dataset</div>
        </div>
      </div>
      <div class="table-wrap">
        <table id="tManagers">
          <thead>
            <tr>
              <th>Region</th>
              <th>Regional Manager</th>
              <th class="num">Revenue</th>
              <th class="num">Profit</th>
              <th class="num">Margin %</th>
              <th class="num">Orders</th>
              <th class="num">Avg Disc %</th>
              <th class="num">Return Rate %</th>
            </tr>
          </thead>
          <tbody></tbody>
        </table>
      </div>
    </div>

    <div class="card">
      <div class="card-header">
        <div>
          <div class="card-title">State-Level Profitability Table</div>
          <div class="card-sub">Click headers to sort; red highlights states losing money</div>
        </div>
        <input class="search-input" id="stateSearch" placeholder="Search state or region…" />
      </div>
      <div class="table-wrap">
        <table id="tStates">
          <thead>
            <tr>
              <th data-col="state">State</th>
              <th data-col="region">Region</th>
              <th class="num" data-col="sales">Revenue</th>
              <th class="num" data-col="profit">Profit</th>
              <th class="num" data-col="margin">Margin %</th>
              <th class="num" data-col="orders">Orders</th>
              <th class="num" data-col="avgDisc">Avg Disc %</th>
            </tr>
          </thead>
          <tbody></tbody>
        </table>
      </div>
    </div>
  </section>

  <!-- TAB 4: WHAT-IF DISCOUNT CAP SIMULATOR -->
  <section class="tab-panel" id="tab-simulator">
    <div class="callout-note">
      <strong>How this sensitivity model works:</strong> For each order line in your active filter slice, list price = <code>Sales / (1 − Discount)</code> and COGS = <code>Sales − Profit</code> (constant unit cost). Capping discount at <em>D%</em> raises unit realized price on lines originally discounted above <em>D%</em>. Adjust <strong>Volume Retention</strong> to stress-test customer price elasticity! <em>Note: This is an illustrative pricing sensitivity model, not a causal forecast.</em>
    </div>
    <div class="sim-controls">
      <div>
        <div class="slider-label">
          <span>Max Allowed Discount Cap</span>
          <span class="slider-val" id="simCapVal">20%</span>
        </div>
        <input type="range" id="simCap" min="0" max="80" step="5" value="20" />
        <div style="font-size:11.5px;color:var(--muted);margin-top:4px;">Recommended executive guardrail: <strong>20% cap</strong></div>
      </div>
      <div>
        <div class="slider-label">
          <span>Volume Retention on Capped Lines</span>
          <span class="slider-val" id="simRetVal">85%</span>
        </div>
        <input type="range" id="simRet" min="50" max="100" step="5" value="85" />
        <div style="font-size:11.5px;color:var(--muted);margin-top:4px;">Assumes 15% of volume drops when heavy discounts are removed</div>
      </div>
    </div>

    <div class="sim-kpi-row">
      <div class="kpi-card">
        <div class="kpi-label">Baseline Profit</div>
        <div class="kpi-value" id="sBaseProfit">$0</div>
        <div class="kpi-sub" id="sBaseMargin">Margin: 0%</div>
      </div>
      <div class="kpi-card teal">
        <div class="kpi-label">Simulated Profit</div>
        <div class="kpi-value" id="sNewProfit">$0</div>
        <div class="kpi-sub" id="sNewMargin">Margin: 0%</div>
      </div>
      <div class="kpi-card blue">
        <div class="kpi-label">Projected Profit Lift</div>
        <div class="kpi-value" id="sLift">$0</div>
        <div class="kpi-sub" id="sLiftPct">+0% vs baseline</div>
      </div>
      <div class="kpi-card amber">
        <div class="kpi-label">Affected Order Lines</div>
        <div class="kpi-value" id="sAffected">0</div>
        <div class="kpi-sub" id="sAffectedPct">0% of current slice</div>
      </div>
    </div>

    <div class="grid-equal">
      <div class="card">
        <div class="card-header">
          <div>
            <div class="card-title">Baseline vs. Simulated Profit by Category</div>
            <div class="card-sub">Shows which category benefits most from discount discipline</div>
          </div>
        </div>
        <div class="chart-box"><canvas id="cSimCat"></canvas></div>
      </div>
      <div class="card">
        <div class="card-header">
          <div>
            <div class="card-title">Baseline vs. Simulated Profit by Region</div>
            <div class="card-sub">Central &amp; East show dramatic margin recovery under a 20% cap</div>
          </div>
        </div>
        <div class="chart-box"><canvas id="cSimReg"></canvas></div>
      </div>
    </div>
  </section>

  <!-- TAB 5: INSIGHTS & ACTION PLAN -->
  <section class="tab-panel" id="tab-insights">
    <div class="grid-2" style="grid-template-columns: 1fr 1fr; margin-bottom:20px;">
      <div class="insight-card coral">
        <h3>1. The Discount Cliff Is the #1 Profit Leak</h3>
        <p>Orders with <strong>0% discount</strong> generate <strong>$321.0K profit (29.5% margin, 0% loss rate)</strong>. The <strong>1,392 lines (13.9%)</strong> discounted <strong>≥30%</strong> lose <strong>−$135.4K</strong> (96.8% loss rate; 100% loss rate at 50–80% off). Discount vs. Margin correlation is <strong>r = −0.864</strong>.</p>
      </div>
      <div class="insight-card amber">
        <h3>2. The Furniture Margin Trap</h3>
        <p>Furniture drives <strong>32.3% of sales ($741.7K)</strong> yet only <strong>6.5% of profit ($18.5K, 2.5% margin)</strong>. <strong>Tables (−$17.7K, −8.6% margin)</strong> and <strong>Bookcases (−$3.5K, −3.0%)</strong> drag down the entire category, while Technology earns <strong>17.4% margin</strong> (50.8% of total profit).</p>
      </div>
      <div class="insight-card coral">
        <h3>3. West’s Hidden 4× Return Spike (Worsening Yearly)</h3>
        <p>West (Anna Andreadi) is the #1 profit region ($108.4K), <strong>but its return rate is 11.7%</strong> — nearly 4× East (3.1%), Central (3.3%), and South (2.9%). Worse, it climbed every year: <strong>9.6% (2015) → 11.0% (2016) → 12.1% (2017) → 13.2% (2018)</strong>. Furniture returns in West hit 14.8%.</p>
      </div>
      <div class="insight-card teal">
        <h3>4. Extreme Geographic &amp; SKU Concentration</h3>
        <p><strong>California &amp; New York</strong> produce <strong>52.5% of company profit</strong> ($150.4K), while <strong>TX, OH, PA, IL &amp; NC</strong> lose <strong>−$78.3K</strong> combined due to 28%–39% average discounting. At the SKU level, the <strong>top 20% of products (370 SKUs)</strong> deliver <strong>76.8% of revenue</strong>.</p>
      </div>
    </div>

    <div class="card" style="margin-bottom:20px;">
      <div class="card-header">
        <div>
          <div class="card-title">Prioritized Action Plan &amp; Strategic Recommendations</div>
          <div class="card-sub">Client-ready roadmap for CFO, VP Sales, and Operations teams</div>
        </div>
      </div>
      <div class="grid-equal" style="margin-bottom:0;">
        <div class="insight-card teal">
          <h3>R1 · Enforce a 20% Discount Approval Guardrail</h3>
          <p>Cap rep-level discounts at 20% across all categories (require VP sign-off above 20%), prioritizing <strong>Central (24.0% avg disc)</strong> and TX/OH/PA/IL/NC.</p>
          <div class="rec-meta">
            <span class="pill pill-teal">Impact: High ($190K–$219K est. lift)</span>
            <span class="pill pill-slate">0–30 Days</span>
            <span class="pill pill-slate">VP Sales &amp; Finance</span>
          </div>
        </div>
        <div class="insight-card amber">
          <h3>R2 · Restructure Furniture Pricing &amp; SKU Mix</h3>
          <p>Audit vendor costs &amp; shipping surcharges for <strong>Tables (63.6% loss rate)</strong> and <strong>Bookcases (47.8%)</strong>. Replace low-margin clearance SKUs with curated bundles alongside profitable Chairs &amp; Furnishings.</p>
          <div class="rec-meta">
            <span class="pill pill-amber">Impact: +$21K–$35K/4yr</span>
            <span class="pill pill-slate">30–90 Days</span>
            <span class="pill pill-slate">Merchandising</span>
          </div>
        </div>
        <div class="insight-card coral">
          <h3>R3 · Launch a West Region Returns Root-Cause Audit</h3>
          <p>Inspect carrier damage, fulfillment accuracy, and packaging for West shipments — especially Furniture (14.8% return rate) &amp; Same-Day/First-Class orders (6.9–7.2% return rate vs. 5.6% Standard).</p>
          <div class="rec-meta">
            <span class="pill pill-coral">Target: Cut 11.7% → &lt;5.0%</span>
            <span class="pill pill-slate">30–60 Days</span>
            <span class="pill pill-slate">Ops &amp; West Mgr</span>
          </div>
        </div>
        <div class="insight-card">
          <h3>R4 · Double Down on Hero SKUs &amp; Q4 Readiness</h3>
          <p>Scale inventory &amp; B2B bundles around high-margin heroes (<strong>Copiers: 37.2% margin, 0% loss rate; Accessories: 25.1%; Paper: 43.4%</strong>) ahead of <strong>Sep–Dec (51.6% of annual sales)</strong>, and target the 14.1%-margin <strong>Home Office</strong> segment.</p>
          <div class="rec-meta">
            <span class="pill pill-teal">Impact: Sustainable Growth</span>
            <span class="pill pill-slate">60–120 Days</span>
            <span class="pill pill-slate">Growth &amp; Supply Chain</span>
          </div>
        </div>
      </div>
    </div>

    <div class="card">
      <div class="card-header">
        <div>
          <div class="card-title">Data Cleaning &amp; Quality Audit Trail</div>
          <div class="card-sub">Full transparency from raw concatenated file to analytics-ready relational tables</div>
        </div>
        <span class="pill pill-teal">Verified Pipeline</span>
      </div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Step</th>
              <th>Issue Found in Raw CSV</th>
              <th>Remediation Applied</th>
              <th class="num">Rows Affected</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td>1. Schema Split</td>
              <td>Raw file (<code>10,800</code> rows) concatenated 3 sheets: Orders, People &amp; Returns</td>
              <td>Split cleanly into <code>superstore_cleaned.csv</code>, <code>regional_managers.csv</code> &amp; <code>returns_cleaned.csv</code></td>
              <td class="num">806</td>
            </tr>
            <tr>
              <td>2. Returns Dedup</td>
              <td>Embedded Returns sheet had duplicate Order IDs</td>
              <td>Deduplicated to <strong>296</strong> unique returned Order IDs; joined as boolean <code>Returned</code> flag</td>
              <td class="num">800 → 296</td>
            </tr>
            <tr>
              <td>3. Null Imputation</td>
              <td>Missing <code>Postal Code</code> for Burlington, Vermont</td>
              <td>Imputed authentic US ZIP code <code>05401</code> and zero-padded all ZIPs to 5 digits</td>
              <td class="num">11</td>
            </tr>
            <tr>
              <td>4. Exact Dedup</td>
              <td>Duplicate line item <code>US-2015-150119</code> / <code>FUR-CH-10002965</code> ($281.37)</td>
              <td>Removed duplicate ignoring <code>Row ID</code> (Row IDs 3406 &amp; 3407)</td>
              <td class="num">1</td>
            </tr>
            <tr>
              <td>5. Type &amp; KPI Prep</td>
              <td>Dates stored as strings; missing business KPIs</td>
              <td>Parsed ISO dates; verified <code>Ship Date ≥ Order Date</code>; engineered Margin %, Ship Days, Discount Bucket</td>
              <td class="num">9,993</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </section>
</main>

<footer class="footer">
  <strong>FUTURE_DS_01 · Business Sales Performance Analytics</strong> — Built for Future Interns (Data Science &amp; Analytics Track) · Source: Tableau/Kaggle Sample Superstore Dataset (2015–2018).
</footer>

<script>
const RAW = {data_json};

// Global Chart instances
const charts = {{}};

// Formatters
const fmtUsd = (v, dec=0) => {{
  const sign = v < 0 ? '-' : '';
  const a = Math.abs(v);
  return sign + '$' + a.toLocaleString('en-US', {{ minimumFractionDigits: dec, maximumFractionDigits: dec }});
}};
const fmtK = (v) => {{
  const sign = v < 0 ? '-' : '';
  const a = Math.abs(v);
  if (a >= 1e6) return sign + '$' + (a/1e6).toFixed(2) + 'M';
  if (a >= 1e3) return sign + '$' + (a/1e3).toFixed(1) + 'K';
  return sign + '$' + a.toFixed(0);
}};
const fmtPct = (v, dec=1) => v.toFixed(dec) + '%';
const shortLabel = (s, n=28) => s.length > n ? s.slice(0, n-1) + '…' : s;

// Populate Filter Dropdowns
function initFilters() {{
  const addOpts = (id, arr) => {{
    const el = document.getElementById(id);
    arr.forEach((v, i) => {{
      const o = document.createElement('option');
      o.value = i;
      o.textContent = v;
      el.appendChild(o);
    }});
    el.addEventListener('change', renderAll);
  }};
  addOpts('fYear', RAW.years);
  addOpts('fRegion', RAW.regions);
  addOpts('fCat', RAW.cats);
  addOpts('fSeg', RAW.segs);
  document.getElementById('btnReset').addEventListener('click', () => {{
    ['fYear','fRegion','fCat','fSeg'].forEach(id => document.getElementById(id).value = 'ALL');
    renderAll();
  }});
}}

// Tabs
document.querySelectorAll('.tab-btn').forEach(btn => {{
  btn.addEventListener('click', () => {{
    document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
    document.querySelectorAll('.tab-panel').forEach(p => p.classList.remove('active'));
    btn.classList.add('active');
    document.getElementById('tab-' + btn.dataset.tab).classList.add('active');
    Object.values(charts).forEach(ch => ch && ch.resize());
  }});
}});

function getFilteredRows() {{
  const fy = document.getElementById('fYear').value;
  const fr = document.getElementById('fRegion').value;
  const fc = document.getElementById('fCat').value;
  const fs = document.getElementById('fSeg').value;
  return RAW.rows.filter(r =>
    (fy === 'ALL' || r[0] == fy) &&
    (fr === 'ALL' || r[2] == fr) &&
    (fc === 'ALL' || r[3] == fc) &&
    (fs === 'ALL' || r[5] == fs)
  );
}}

function makeOrUpdate(key, canvasId, config) {{
  if (charts[key]) charts[key].destroy();
  const ctx = document.getElementById(canvasId).getContext('2d');
  charts[key] = new Chart(ctx, config);
}}

Chart.defaults.font.family = "'Inter', sans-serif";
Chart.defaults.color = '#64748B';

let currentRows = [];
let subSort = {{ col: 'profit', dir: -1 }};
let stateSort = {{ col: 'profit', dir: -1 }};

function renderAll() {{
  const rows = getFilteredRows();
  currentRows = rows;

  const fy = document.getElementById('fYear').value;
  const fr = document.getElementById('fRegion').value;
  const fc = document.getElementById('fCat').value;
  const fs = document.getElementById('fSeg').value;
  const parts = [];
  if (fy !== 'ALL') parts.push(RAW.years[fy]);
  if (fr !== 'ALL') parts.push(RAW.regions[fr] + ' Region');
  if (fc !== 'ALL') parts.push(RAW.cats[fc]);
  if (fs !== 'ALL') parts.push(RAW.segs[fs] + ' Segment');
  document.getElementById('sliceSummary').innerHTML =
    `Showing <strong>${{rows.length.toLocaleString()}}</strong> of 9,993 order lines` +
    (parts.length ? ` — filtered to: <strong>${{parts.join(' · ')}}</strong>` : ` across <strong>2015–2018</strong>.`);

  // Aggregate KPIs
  let sales=0, profit=0, units=0, discSum=0, lossLines=0, retSales=0;
  const ordSet = new Set(), retOrdSet = new Set(), custSet = new Set();
  for (const r of rows) {{
    sales += r[10];
    profit += r[11];
    units += r[12];
    discSum += r[13];
    if (r[11] < 0) lossLines++;
    ordSet.add(r[7]);
    custSet.add(r[8]);
    if (r[14] === 1) {{ retOrdSet.add(r[7]); retSales += r[10]; }}
  }}
  const nOrd = ordSet.size;
  const margin = sales > 0 ? profit / sales * 100 : 0;
  const aov = nOrd > 0 ? sales / nOrd : 0;
  const avgDisc = rows.length ? discSum / rows.length : 0;
  const lossPct = rows.length ? lossLines / rows.length * 100 : 0;
  const retRate = nOrd > 0 ? retOrdSet.size / nOrd * 100 : 0;

  document.getElementById('kSales').textContent = fmtK(sales);
  document.getElementById('kSalesSub').textContent = 'Net excl. returns: ' + fmtK(sales - retSales);
  document.getElementById('kProfit').textContent = fmtK(profit);
  document.getElementById('kMarginSub').textContent = `Margin: ${{fmtPct(margin)}}`;
  document.getElementById('kOrders').textContent = nOrd.toLocaleString();
  document.getElementById('kAovSub').textContent = `AOV: ${{fmtUsd(aov)}}`;
  document.getElementById('kDisc').textContent = fmtPct(avgDisc);
  document.getElementById('kLossSub').textContent = `Loss lines: ${{fmtPct(lossPct)}} (${{lossLines}})`;
  document.getElementById('kRetRate').textContent = fmtPct(retRate);
  document.getElementById('kRetSalesSub').textContent = `Returned: ${{fmtK(retSales)}} (${{retOrdSet.size}} ord)`;
  document.getElementById('kCust').textContent = custSet.size.toLocaleString();
  document.getElementById('kUnitsSub').textContent = `Units sold: ${{units.toLocaleString()}}`;

  renderOverviewCharts(rows, sales, profit);
  renderProductChartsAndTable(rows);
  renderRegionalChartsAndTables(rows);
  renderSimulator(rows);
}}

function renderOverviewCharts(rows, totalSales, totalProfit) {{
  // Monthly
  const mMap = {{}};
  rows.forEach(r => {{
    const m = RAW.months[r[1]];
    if (!mMap[m]) mMap[m] = {{ s:0, p:0 }};
    mMap[m].s += r[10]; mMap[m].p += r[11];
  }});
  const mKeys = Object.keys(mMap).sort();
  makeOrUpdate('monthly', 'cMonthly', {{
    type: 'line',
    data: {{
      labels: mKeys,
      datasets: [
        {{ label: 'Revenue ($)', data: mKeys.map(k => +mMap[k].s.toFixed(0)), borderColor: '#1E3A5F', backgroundColor: 'rgba(30,58,95,0.08)', fill: true, tension: 0.25, borderWidth: 2, pointRadius: 2 }},
        {{ label: 'Profit ($)', data: mKeys.map(k => +mMap[k].p.toFixed(0)), borderColor: '#0D9488', backgroundColor: 'rgba(13,148,136,0.08)', fill: false, tension: 0.25, borderWidth: 2, pointRadius: 2 }}
      ]
    }},
    options: {{
      responsive: true, maintainAspectRatio: false,
      interaction: {{ mode: 'index', intersect: false }},
      plugins: {{ legend: {{ position: 'top', align: 'end' }}, tooltip: {{ callbacks: {{ label: c => `${{c.dataset.label}}: ${{fmtUsd(c.raw)}}` }} }} }},
      scales: {{
        x: {{ grid: {{ display: false }}, ticks: {{ maxTicksLimit: 12, font: {{ size: 10.5 }} }} }},
        y: {{ ticks: {{ callback: v => fmtK(v) }}, grid: {{ color: '#F1F5F9' }} }}
      }}
    }}
  }});

  // Category Share
  const cAgg = RAW.cats.map(() => ({{ s:0, p:0 }}));
  rows.forEach(r => {{ cAgg[r[3]].s += r[10]; cAgg[r[3]].p += r[11]; }});
  makeOrUpdate('catShare', 'cCatShare', {{
    type: 'bar',
    data: {{
      labels: RAW.cats,
      datasets: [
        {{ label: 'Revenue Share %', data: cAgg.map(x => totalSales ? +(x.s/totalSales*100).toFixed(1) : 0), backgroundColor: '#1E3A5F', borderRadius: 5 }},
        {{ label: 'Profit Share %', data: cAgg.map(x => totalProfit ? +(x.p/totalProfit*100).toFixed(1) : 0), backgroundColor: cAgg.map(x => (x.s && x.p/x.s < 0.05) ? '#DC2626' : '#0D9488'), borderRadius: 5 }}
      ]
    }},
    options: {{
      responsive: true, maintainAspectRatio: false,
      plugins: {{ legend: {{ position: 'top', align: 'end' }}, tooltip: {{ callbacks: {{ label: c => `${{c.dataset.label}}: ${{c.raw}}%` }} }} }},
      scales: {{
        x: {{ grid: {{ display: false }} }},
        y: {{ ticks: {{ callback: v => v + '%' }}, grid: {{ color: '#F1F5F9' }} }}
      }}
    }}
  }});

  // Discount Buckets
  const bNames = ['0% (No Disc)', '10–15%', '20%', '30–40%', '50–80%'];
  const bProfit = [0,0,0,0,0], bSales = [0,0,0,0,0];
  rows.forEach(r => {{
    const d = r[13];
    const i = d === 0 ? 0 : d <= 15 ? 1 : d <= 25 ? 2 : d <= 45 ? 3 : 4;
    bProfit[i] += r[11]; bSales[i] += r[10];
  }});
  makeOrUpdate('discBucket', 'cDiscBucket', {{
    type: 'bar',
    data: {{
      labels: bNames,
      datasets: [{{
        label: 'Total Profit ($)',
        data: bProfit.map(v => +v.toFixed(0)),
        backgroundColor: bProfit.map(v => v >= 0 ? '#0D9488' : '#DC2626'),
        borderRadius: 5
      }}]
    }},
    options: {{
      responsive: true, maintainAspectRatio: false,
      plugins: {{
        legend: {{ display: false }},
        tooltip: {{ callbacks: {{ label: c => {{
          const m = bSales[c.dataIndex] ? (bProfit[c.dataIndex]/bSales[c.dataIndex]*100).toFixed(1) : '0.0';
          return `Profit: ${{fmtUsd(c.raw)}} (${{m}}% margin)`;
        }} }} }}
      }},
      scales: {{
        x: {{ grid: {{ display: false }} }},
        y: {{ ticks: {{ callback: v => fmtK(v) }}, grid: {{ color: '#F1F5F9' }} }}
      }}
    }}
  }});

  // Region
  const rAgg = RAW.regions.map(() => ({{ s:0, p:0 }}));
  rows.forEach(r => {{ rAgg[r[2]].s += r[10]; rAgg[r[2]].p += r[11]; }});
  makeOrUpdate('region', 'cRegion', {{
    type: 'bar',
    data: {{
      labels: RAW.regions,
      datasets: [
        {{ label: 'Revenue ($)', data: rAgg.map(x => +x.s.toFixed(0)), backgroundColor: '#1E3A5F', borderRadius: 5 }},
        {{ label: 'Profit ($)', data: rAgg.map(x => +x.p.toFixed(0)), backgroundColor: '#0D9488', borderRadius: 5 }}
      ]
    }},
    options: {{
      responsive: true, maintainAspectRatio: false,
      plugins: {{ legend: {{ position: 'top', align: 'end' }}, tooltip: {{ callbacks: {{ label: c => `${{c.dataset.label}}: ${{fmtUsd(c.raw)}}` }} }} }},
      scales: {{
        x: {{ grid: {{ display: false }} }},
        y: {{ ticks: {{ callback: v => fmtK(v) }}, grid: {{ color: '#F1F5F9' }} }}
      }}
    }}
  }});
}}

function renderProductChartsAndTable(rows) {{
  const pMap = new Map();
  const sMap = new Map();
  rows.forEach(r => {{
    let p = pMap.get(r[9]);
    if (!p) {{ p = {{ name: RAW.prods[r[9]], s:0, p:0 }}; pMap.set(r[9], p); }}
    p.s += r[10]; p.p += r[11];

    let sc = sMap.get(r[4]);
    if (!sc) {{ sc = {{ subcat: RAW.subcats[r[4]], cat: RAW.cats[r[3]], sales:0, profit:0, units:0, discSum:0, lines:0, loss:0 }}; sMap.set(r[4], sc); }}
    sc.sales += r[10]; sc.profit += r[11]; sc.units += r[12]; sc.discSum += r[13]; sc.lines++;
    if (r[11] < 0) sc.loss++;
  }});

  const allProds = Array.from(pMap.values());
  const top10 = [...allProds].sort((a,b) => b.s - a.s).slice(0,10);
  const bot10 = [...allProds].sort((a,b) => a.p - b.p).slice(0,10);

  makeOrUpdate('topProds', 'cTopProds', {{
    type: 'bar',
    data: {{
      labels: top10.map(x => shortLabel(x.name, 30)),
      datasets: [{{
        label: 'Revenue ($)',
        data: top10.map(x => +x.s.toFixed(0)),
        backgroundColor: top10.map(x => x.p < 0 ? '#DC2626' : (x.p/x.s < 0.05 ? '#D97706' : '#0D9488')),
        borderRadius: 4
      }}]
    }},
    options: {{
      indexAxis: 'y', responsive: true, maintainAspectRatio: false,
      plugins: {{ legend: {{ display: false }}, tooltip: {{ callbacks: {{
        title: c => top10[c[0].dataIndex].name,
        label: c => {{
          const x = top10[c.dataIndex];
          return `Sales: ${{fmtUsd(x.s)}} | Profit: ${{fmtUsd(x.p)}} (${{x.s ? (x.p/x.s*100).toFixed(1) : 0}}%)`;
        }}
      }} }} }},
      scales: {{ x: {{ ticks: {{ callback: v => fmtK(v) }}, grid: {{ color: '#F1F5F9' }} }}, y: {{ grid: {{ display: false }}, ticks: {{ font: {{ size: 11 }} }} }} }}
    }}
  }});

  makeOrUpdate('botProds', 'cBotProds', {{
    type: 'bar',
    data: {{
      labels: bot10.map(x => shortLabel(x.name, 30)),
      datasets: [{{
        label: 'Profit ($)',
        data: bot10.map(x => +x.p.toFixed(0)),
        backgroundColor: bot10.map(x => x.p < 0 ? '#DC2626' : '#64748B'),
        borderRadius: 4
      }}]
    }},
    options: {{
      indexAxis: 'y', responsive: true, maintainAspectRatio: false,
      plugins: {{ legend: {{ display: false }}, tooltip: {{ callbacks: {{
        title: c => bot10[c[0].dataIndex].name,
        label: c => `Profit: ${{fmtUsd(bot10[c.dataIndex].p)}} | Sales: ${{fmtUsd(bot10[c.dataIndex].s)}}`
      }} }} }},
      scales: {{ x: {{ ticks: {{ callback: v => fmtK(v) }}, grid: {{ color: '#F1F5F9' }} }}, y: {{ grid: {{ display: false }}, ticks: {{ font: {{ size: 11 }} }} }} }}
    }}
  }});

  window._subData = Array.from(sMap.values()).map(x => ({{
    ...x,
    margin: x.sales ? x.profit/x.sales*100 : 0,
    avgDisc: x.lines ? x.discSum/x.lines : 0,
    lossRate: x.lines ? x.loss/x.lines*100 : 0
  }}));
  drawSubTable();
}}

function drawSubTable() {{
  const q = (document.getElementById('subSearch').value || '').toLowerCase();
  const data = (window._subData || []).filter(x => x.subcat.toLowerCase().includes(q) || x.cat.toLowerCase().includes(q));
  data.sort((a,b) => {{
    const va = a[subSort.col], vb = b[subSort.col];
    return typeof va === 'string' ? va.localeCompare(vb) * subSort.dir : (va - vb) * subSort.dir;
  }});
  const tb = document.querySelector('#tSubCat tbody');
  tb.innerHTML = data.map(x => `
    <tr>
      <td><strong>${{x.subcat}}</strong></td>
      <td>${{x.cat}}</td>
      <td class="num">${{fmtUsd(x.sales)}}</td>
      <td class="num ${{x.profit < 0 ? 'neg' : 'pos'}}">${{fmtUsd(x.profit)}}</td>
      <td class="num ${{x.margin < 0 ? 'neg' : (x.margin < 10 ? 'warn' : 'pos')}}">${{fmtPct(x.margin)}}</td>
      <td class="num">${{x.units.toLocaleString()}}</td>
      <td class="num">${{fmtPct(x.avgDisc)}}</td>
      <td class="num ${{x.lossRate > 35 ? 'neg' : ''}}">${{fmtPct(x.lossRate)}}</td>
    </tr>`).join('');
}}

function renderRegionalChartsAndTables(rows) {{
  const rStats = RAW.regions.map(name => ({{ name, mgr: RAW.managers[name], sales:0, profit:0, discSum:0, lines:0, ord:new Set(), ret:new Set() }}));
  const stMap = new Map();
  rows.forEach(r => {{
    const rs = rStats[r[2]];
    rs.sales += r[10]; rs.profit += r[11]; rs.discSum += r[13]; rs.lines++;
    rs.ord.add(r[7]); if (r[14] === 1) rs.ret.add(r[7]);

    let st = stMap.get(r[6]);
    if (!st) {{ st = {{ state: RAW.states[r[6]], region: RAW.regions[r[2]], sales:0, profit:0, discSum:0, lines:0, ord:new Set() }}; stMap.set(r[6], st); }}
    st.sales += r[10]; st.profit += r[11]; st.discSum += r[13]; st.lines++; st.ord.add(r[7]);
  }});

  makeOrUpdate('regDiag', 'cRegDiag', {{
    type: 'bar',
    data: {{
      labels: rStats.map(x => x.name),
      datasets: [
        {{ label: 'Avg Discount %', data: rStats.map(x => x.lines ? +(x.discSum/x.lines).toFixed(1) : 0), backgroundColor: '#D97706', borderRadius: 5 }},
        {{ label: 'Order Return Rate %', data: rStats.map(x => x.ord.size ? +(x.ret.size/x.ord.size*100).toFixed(1) : 0), backgroundColor: '#DC2626', borderRadius: 5 }}
      ]
    }},
    options: {{
      responsive: true, maintainAspectRatio: false,
      plugins: {{ legend: {{ position: 'top', align: 'end' }}, tooltip: {{ callbacks: {{ label: c => `${{c.dataset.label}}: ${{c.raw}}%` }} }} }},
      scales: {{ x: {{ grid: {{ display: false }} }}, y: {{ ticks: {{ callback: v => v + '%' }}, grid: {{ color: '#F1F5F9' }} }} }}
    }}
  }});

  const wy = RAW.west_returns_by_year;
  const wyKeys = Object.keys(wy).sort();
  makeOrUpdate('westRet', 'cWestRet', {{
    type: 'line',
    data: {{
      labels: wyKeys,
      datasets: [{{
        label: 'West Return Rate %',
        data: wyKeys.map(k => wy[k].return_rate_pct),
        borderColor: '#DC2626',
        backgroundColor: 'rgba(220,38,38,0.1)',
        fill: true, tension: 0.2, borderWidth: 2.5, pointRadius: 5, pointBackgroundColor: '#DC2626'
      }}]
    }},
    options: {{
      responsive: true, maintainAspectRatio: false,
      plugins: {{ legend: {{ position: 'top', align: 'end' }}, tooltip: {{ callbacks: {{ label: c => `${{c.raw}}% (${{wy[wyKeys[c.dataIndex]].returned_orders}}/${{wy[wyKeys[c.dataIndex]].orders}} orders)` }} }} }},
      scales: {{
        x: {{ grid: {{ display: false }} }},
        y: {{ min: 0, max: 18, ticks: {{ callback: v => v + '%' }}, grid: {{ color: '#F1F5F9' }} }}
      }}
    }}
  }});

  document.querySelector('#tManagers tbody').innerHTML = rStats.sort((a,b) => b.profit - a.profit).map(x => {{
    const m = x.sales ? x.profit/x.sales*100 : 0;
    const d = x.lines ? x.discSum/x.lines : 0;
    const rr = x.ord.size ? x.ret.size/x.ord.size*100 : 0;
    return `<tr>
      <td><strong>${{x.name}}</strong></td>
      <td>${{x.mgr}}</td>
      <td class="num">${{fmtUsd(x.sales)}}</td>
      <td class="num ${{x.profit < 0 ? 'neg' : 'pos'}}">${{fmtUsd(x.profit)}}</td>
      <td class="num ${{m < 10 ? 'warn' : 'pos'}}">${{fmtPct(m)}}</td>
      <td class="num">${{x.ord.size.toLocaleString()}}</td>
      <td class="num ${{d > 20 ? 'neg' : ''}}">${{fmtPct(d)}}</td>
      <td class="num ${{rr > 8 ? 'neg' : ''}}">${{fmtPct(rr)}}</td>
    </tr>`;
  }}).join('');

  window._stateData = Array.from(stMap.values()).map(x => ({{
    state: x.state, region: x.region, sales: x.sales, profit: x.profit,
    margin: x.sales ? x.profit/x.sales*100 : 0,
    orders: x.ord.size, avgDisc: x.lines ? x.discSum/x.lines : 0
  }}));
  drawStateTable();
}}

function drawStateTable() {{
  const q = (document.getElementById('stateSearch').value || '').toLowerCase();
  const data = (window._stateData || []).filter(x => x.state.toLowerCase().includes(q) || x.region.toLowerCase().includes(q));
  data.sort((a,b) => {{
    const va = a[stateSort.col], vb = b[stateSort.col];
    return typeof va === 'string' ? va.localeCompare(vb) * stateSort.dir : (va - vb) * stateSort.dir;
  }});
  document.querySelector('#tStates tbody').innerHTML = data.map(x => `
    <tr>
      <td><strong>${{x.state}}</strong></td>
      <td>${{x.region}}</td>
      <td class="num">${{fmtUsd(x.sales)}}</td>
      <td class="num ${{x.profit < 0 ? 'neg' : 'pos'}}">${{fmtUsd(x.profit)}}</td>
      <td class="num ${{x.margin < 0 ? 'neg' : (x.margin < 10 ? 'warn' : 'pos')}}">${{fmtPct(x.margin)}}</td>
      <td class="num">${{x.orders.toLocaleString()}}</td>
      <td class="num ${{x.avgDisc > 25 ? 'neg' : ''}}">${{fmtPct(x.avgDisc)}}</td>
    </tr>`).join('');
}}

function renderSimulator(rows) {{
  const cap = +document.getElementById('simCap').value;
  const ret = +document.getElementById('simRet').value / 100.0;
  document.getElementById('simCapVal').textContent = cap + '%';
  document.getElementById('simRetVal').textContent = Math.round(ret * 100) + '%';

  let baseS=0, baseP=0, newS=0, newP=0, affected=0;
  const catBase = RAW.cats.map(() => 0), catNew = RAW.cats.map(() => 0);
  const regBase = RAW.regions.map(() => 0), regNew = RAW.regions.map(() => 0);

  for (const r of rows) {{
    const s = r[10], p = r[11], d = r[13] / 100.0;
    baseS += s; baseP += p;
    catBase[r[3]] += p; regBase[r[2]] += p;

    let ns = s, np = p;
    if (d > cap / 100.0) {{
      affected++;
      const listPrice = s / (1 - d);
      const cogs = s - p;
      const newUnitSales = listPrice * (1 - cap / 100.0);
      ns = newUnitSales * ret;
      np = (newUnitSales - cogs) * ret;
    }}
    newS += ns; newP += np;
    catNew[r[3]] += np; regNew[r[2]] += np;
  }}

  const lift = newP - baseP;
  const liftPct = baseP !== 0 ? (lift / Math.abs(baseP) * 100) : 0;
  document.getElementById('sBaseProfit').textContent = fmtK(baseP);
  document.getElementById('sBaseMargin').textContent = `Margin: ${{fmtPct(baseS ? baseP/baseS*100 : 0)}}`;
  document.getElementById('sNewProfit').textContent = fmtK(newP);
  document.getElementById('sNewMargin').textContent = `Margin: ${{fmtPct(newS ? newP/newS*100 : 0)}}`;
  document.getElementById('sLift').textContent = (lift >= 0 ? '+' : '') + fmtK(lift);
  document.getElementById('sLiftPct').textContent = `${{lift >= 0 ? '+' : ''}}${{liftPct.toFixed(1)}}% vs baseline`;
  document.getElementById('sAffected').textContent = affected.toLocaleString();
  document.getElementById('sAffectedPct').textContent = `${{rows.length ? (affected/rows.length*100).toFixed(1) : 0}}% of current slice`;

  makeOrUpdate('simCat', 'cSimCat', {{
    type: 'bar',
    data: {{
      labels: RAW.cats,
      datasets: [
        {{ label: 'Baseline Profit', data: catBase.map(v => +v.toFixed(0)), backgroundColor: '#94A3B8', borderRadius: 5 }},
        {{ label: 'Simulated Profit', data: catNew.map(v => +v.toFixed(0)), backgroundColor: '#0D9488', borderRadius: 5 }}
      ]
    }},
    options: {{
      responsive: true, maintainAspectRatio: false,
      plugins: {{ legend: {{ position: 'top', align: 'end' }}, tooltip: {{ callbacks: {{ label: c => `${{c.dataset.label}}: ${{fmtUsd(c.raw)}}` }} }} }},
      scales: {{ x: {{ grid: {{ display: false }} }}, y: {{ ticks: {{ callback: v => fmtK(v) }}, grid: {{ color: '#F1F5F9' }} }} }}
    }}
  }});

  makeOrUpdate('simReg', 'cSimReg', {{
    type: 'bar',
    data: {{
      labels: RAW.regions,
      datasets: [
        {{ label: 'Baseline Profit', data: regBase.map(v => +v.toFixed(0)), backgroundColor: '#94A3B8', borderRadius: 5 }},
        {{ label: 'Simulated Profit', data: regNew.map(v => +v.toFixed(0)), backgroundColor: '#1E3A5F', borderRadius: 5 }}
      ]
    }},
    options: {{
      responsive: true, maintainAspectRatio: false,
      plugins: {{ legend: {{ position: 'top', align: 'end' }}, tooltip: {{ callbacks: {{ label: c => `${{c.dataset.label}}: ${{fmtUsd(c.raw)}}` }} }} }},
      scales: {{ x: {{ grid: {{ display: false }} }}, y: {{ ticks: {{ callback: v => fmtK(v) }}, grid: {{ color: '#F1F5F9' }} }} }}
    }}
  }});
}}

// Table search & sorting listeners
document.getElementById('subSearch').addEventListener('input', drawSubTable);
document.getElementById('stateSearch').addEventListener('input', drawStateTable);
document.querySelectorAll('#tSubCat th[data-col]').forEach(th => {{
  th.addEventListener('click', () => {{
    const col = th.dataset.col;
    subSort = subSort.col === col ? {{ col, dir: -subSort.dir }} : {{ col, dir: -1 }};
    drawSubTable();
  }});
}});
document.querySelectorAll('#tStates th[data-col]').forEach(th => {{
  th.addEventListener('click', () => {{
    const col = th.dataset.col;
    stateSort = stateSort.col === col ? {{ col, dir: -stateSort.dir }} : {{ col, dir: -1 }};
    drawStateTable();
  }});
}});
document.getElementById('simCap').addEventListener('input', () => renderSimulator(currentRows));
document.getElementById('simRet').addEventListener('input', () => renderSimulator(currentRows));

initFilters();
renderAll();
</script>
</body>
</html>
"""

    out_path = DASH_DIR / "index.html"
    out_path.write_text(html, encoding="utf-8")
    print(f"Dashboard generated: {out_path} ({out_path.stat().st_size / 1024:.1f} KB)")
    print(f"Embedded {len(rows):,} exact order-line records for instant cross-filtering.")


if __name__ == "__main__":
    main()
