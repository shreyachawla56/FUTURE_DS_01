# Executive Business Sales Performance Report
**Project:** `FUTURE_DS_01` — Business Sales Performance Analytics  
**Dataset:** Sample Superstore (US Retail, 2015–2018 · `9,993` cleaned order lines · `5,009` orders · `793` customers)  
**Prepared for:** Executive Leadership (CEO, CFO, VP Sales, Regional Managers & Operations)  
**Track:** Data Science & Analytics — Future Interns

---

## 1. Executive Summary

Over the four-year period **2015–2018**, Superstore generated **$2,296,919.49** in gross revenue (**$2,116,415.21** net of returns) and **$286,409.08** in profit (**12.47% overall profit margin**). While top-line growth accelerated strongly (**14.85% Sales CAGR**, **23.54% Profit CAGR**), profitability is held back by **three high-impact, addressable leaks**:

1. **The Discount Cliff (`r = −0.864`):** Every transaction discounted **30% or more** turns sharply unprofitable. These **1,392 order lines (13.9% of rows)** destroyed **−$135,364.00** in profit (**96.8% loss rate**; **100% loss rate** at 50–80% off).
2. **The Furniture Margin Trap:** Furniture produces **32.3% of revenue ($741.7K)** yet contributes only **6.5% of profit ($18.5K, 2.49% margin)**, dragged down by **Tables (−$17,725)** and **Bookcases (−$3,473)**.
3. **West Region's Hidden Return Escalation:** West (Anna Andreadi) leads revenue and profit, yet suffers an **11.73% order return rate** — nearly **4×** the other three regions (2.9%–3.3%) — and climbing every year from **9.58% (2015)** to **13.20% (2018)**.

> **Headline Opportunity:** Introducing a strict **20% discount cap guardrail** (requiring VP approval above 20%) is modeled to recover **+$189.8K to +$219.2K** in 4-year profit (lifting margin from **12.5%** to **~20.1%–20.6%**), depending on assumed customer volume retention.

---

## 2. Headline KPI Scorecard

| Metric | Value | Business Context |
|---|---|---|
| **Total Gross Sales** | `$2,296,919.49` | +51.5% from 2015 (`$484.0K`) to 2018 (`$733.2K`) |
| **Net Sales (excl. returns)** | `$2,116,415.21` | `296` matched returned orders (`$180,504.28` sales) |
| **Total Profit** | `$286,409.08` | **23.54% CAGR** (2015 → 2018) |
| **Overall Profit Margin** | `12.47%` | Range across years: `10.24%` (2015) – `13.43%` (2017) |
| **Total Orders** | `5,009` | Average Order Value (AOV): **`$458.56`** |
| **Unique Customers** | `793` | **`98.5%`** repeat customer rate |
| **Total Units Sold** | `37,871` | Across `1,850` unique product names (`1,862` product IDs) |
| **Average Discount** | `15.62%` | Median `20.0%`; max `80.0%` |
| **Loss-Making Order Lines** | `1,870` (`18.7%`) | Cumulative line-item losses: **`−$156,119.23`** |
| **Average Shipping Lead Time** | `3.96 days` | Standard: `5.0d` · Second: `3.2d` · First: `2.2d` · Same Day: `0.0d` |

---

## 3. Data Cleaning & Quality Audit

The raw Kaggle/Tableau export (`data/superstore_raw.csv`, **10,800 rows**) unexpectedly embedded **three Excel sheets concatenated into a single CSV**. Rather than discarding those rows blindly, the pipeline (`scripts/01_clean_and_analyze.py`) performed full relational normalization:

| Step | Issue Discovered | Remediation Applied | Result |
|---|---|---|---|
| **1. Multi-sheet split** | Embedded `Person` (Regional Managers) and `Returned` tables at rows `9994–10799` | Split cleanly into `superstore_cleaned.csv`, `regional_managers.csv`, and `returns_cleaned.csv` | `806` rows normalized |
| **2. Returns dedup** | Embedded Returns block had duplicate Order IDs | Deduplicated from `800` rows → **`296` unique returned Order IDs**; merged as `Returned` flag | `296/296` matched orders |
| **3. Missing ZIP codes** | `11` rows missing `Postal Code`, all in **Burlington, Vermont** | Imputed authentic ZIP code **`05401`** and zero-padded all ZIPs to 5 digits | `0` nulls remaining |
| **4. Exact duplicate** | Order `US-2015-150119` / `FUR-CH-10002965` (`$281.372`, Row IDs `3406` & `3407`) | Removed duplicate ignoring `Row ID` | **`9,993` unique lines** |
| **5. Type & KPI prep** | String dates; no margin/lead-time columns | Parsed ISO dates, validated `Ship Date ≥ Order Date`, added `Profit Margin %`, `Ship Days`, `Discount Bucket`, `Is Loss` | Pipeline verified |

---

## 4. Key Analytical Findings

### 4.1 Revenue Growth & Seasonality (`charts/01_revenue_profit_trend.png`)
| Year | Sales | YoY Sales | Profit | YoY Profit | Margin % | Orders |
|---|---|---|---|---|---|---|
| **2015** | `$483,966` | — | `$49,556` | — | `10.24%` | `969` |
| **2016** | `$470,533` | `−2.78%` | `$61,619` | `+24.34%` | `13.10%` | `1,038` |
| **2017** | `$609,206` | `+29.47%` | `$81,795` | `+32.74%` | `13.43%` | `1,315` |
| **2018** | `$733,215` | `+20.36%` | `$93,439` | `+14.24%` | `12.74%` | `1,687` |

- **Strong Q4 Concentration:** Q4 alone generates **38.2% of annual revenue** and **38.6% of profit**. The four-month peak (**Sep–Dec**) accounts for **51.6%** of total revenue.
- **Peak vs. Trough:** November averages **`$88.1K`/month** (**5.9×** February's **`$14.9K`/month** trough). All-time peak month: **November 2018 (`$118.4K`)**.

### 4.2 The Discount Cliff (`charts/04_discount_impact_cliff.png`)
| Discount Tier | Order Lines | Sales | Profit | Margin % | Loss Rate % |
|---|---|---|---|---|---|
| **0% (No Discount)** | `4,798` | `$1,087,908` | **`+$320,988`** | **`+29.51%`** | **`0.0%`** |
| **10–15%** | `146` | `$81,928` | `+$10,448` | `+12.75%` | `14.4%` |
| **20%** | `3,657` | `$764,594` | `+$90,337` | `+11.82%` | `13.7%` |
| **30–40%** | `470` | `$239,342` | **`−$38,299`** | **`−16.00%`** | **`90.4%`** |
| **50–80%** | `922` | `$123,147` | **`−$97,065`** | **`−78.82%`** | **`100.0%`** |

- Correlation between **Discount %** and **Profit Margin %** is **`r = −0.864`**.
- **Sensitivity Model — Capping Discounts at 20%** *(assuming constant unit COGS and list price; illustrative sensitivity, not a causal forecast)*:

| Volume Retention Assumption (on 30%+ discounted lines) | Projected Sales | Projected Profit | Profit Lift | Projected Margin % |
|---|---|---|---|---|
| **0% volume loss** *(upper bound)* | `$2,516,070` | `$505,560` | **`+$219,151`** | `20.09%` |
| **15% volume loss** *(base case)* | `$2,428,824` | `$492,992` | **`+$206,583`** | `20.30%` |
| **25% volume loss** *(conservative)* | `$2,370,660` | `$484,613` | **`+$198,204`** | `20.44%` |
| **35% volume loss** *(stress test)* | `$2,312,496` | `$476,235` | **`+$189,825`** | `20.59%` |

### 4.3 Category & Sub-Category Profitability (`charts/02_category_subcategory_profit.png`)
| Category | Sales | Rev Share | Profit | Profit Share | Margin % | Avg Disc | Return Rate |
|---|---|---|---|---|---|---|---|
| **Technology** | `$836,154` | `36.4%` | `$145,455` | **`50.8%`** | **`17.40%`** | `13.2%` | `8.0%` |
| **Furniture** | `$741,718` | `32.3%` | `$18,463` | **`6.5%`** | **`2.49%`** | `17.4%` | `7.7%` |
| **Office Supplies** | `$719,047` | `31.3%` | `$122,491` | **`42.8%`** | **`17.04%`** | `15.7%` | `6.3%` |

- **Top Profit Engines:** Copiers (`$55.6K`, `37.2%` margin, `0%` loss rate), Phones (`$44.5K`, `13.5%`), Accessories (`$41.9K`, `25.1%`), Paper (`$34.1K`, `43.4%`, `0%` loss rate).
- **Loss-Making Sub-Categories:** Tables (`−$17.7K`, `−8.6%`, `63.6%` loss rate), Bookcases (`−$3.5K`, `−3.0%`, `47.8%` loss rate), Supplies (`−$1.2K`, `−2.6%`).

### 4.4 Regional Performance & Escalating West Returns (`charts/03_regional_performance.png`)
| Region | Regional Manager | Sales | Profit | Margin % | Avg Disc % | Return Rate % |
|---|---|---|---|---|---|---|
| **West** | Anna Andreadi | `$725,458` | `$108,418` | `14.94%` | `10.9%` | **`11.73%`** |
| **East** | Chuck Magee | `$678,500` | `$91,535` | `13.49%` | `14.5%` | `3.14%` |
| **Central** | Kelly Williams | `$501,240` | `$39,706` | **`7.92%`** | **`24.0%`** | `3.32%` |
| **South** | Cassandra Brandow | `$391,722` | `$46,749` | `11.93%` | `14.7%` | `2.92%` |

- **State Concentration:** California (`$76.4K`) and New York (`$74.0K`) generate **52.5% of total profit**.
- **Top 5 Loss States (`−$78.3K` combined):** Texas (`−$25.7K`, `37.0%` avg disc), Ohio (`−$17.0K`, `32.5%`), Pennsylvania (`−$15.6K`, `32.9%`), Illinois (`−$12.6K`, `39.0%`), North Carolina (`−$7.5K`, `28.4%`).
- **West Return Escalation:** `9.58%` (2015) → `10.95%` (2016) → `12.09%` (2017) → **`13.20%` (2018)**. Highest category return rate in West: **Furniture (`14.79%`)**, followed by Technology (`13.88%`) and Office Supplies (`12.75%`).

### 4.5 Product Concentration, Segments & Shipping (`charts/05` & `06`)
- **Pareto Rule:** The **top 20% of unique products (`370` SKUs)** generate **76.8% of revenue**.
- **Hero SKU:** *Canon imageCLASS 2200 Advanced Copier* — **`$61,600` sales, `$25,200` profit (`40.9%` margin)**, representing **8.8%** of total company profit.
- **Biggest Bleeders:** *Cubify CubeX 3D Printer Double Head Print* (`−$8,880` at `53.3%` disc), *Lexmark MX611dhe* (`−$4,590` at `40.0%` disc), *Cubify CubeX Triple Head Print* (`−$3,840` at `50.0%` disc).
- **Segments:** Consumer (`50.6%` sales, `11.55%` margin), Corporate (`30.7%` sales, `13.03%` margin), Home Office (`18.7%` sales, **`14.05%` highest margin** & `$472` highest AOV).
- **Shipping:** Standard Class handles `59.8%` of orders (`5.0d` avg, `5.6%` return rate). Faster tiers show slightly higher return rates (First Class: `6.9%`, Same Day: `7.2%`).

---

## 5. Prioritized Strategic Recommendations

| Priority | Action | Owner | Timeline | Success Metric / Target |
|---|---|---|---|---|
| **P1 · Immediate** | **Enforce a 20% discount cap** across sales reps; require VP approval for any exception. Start with **Central** and **TX, OH, PA, IL, NC**. | VP Sales & Finance | `0–30 days` | Cut avg discount in Central from `24.0%` → `<15%`; lift margin toward `18–20%` |
| **P2 · Urgent** | **Audit West Region fulfillment & packaging** to uncover why return rate climbed to `13.2%` in 2018 (Furniture: `14.8%`). | Operations & West Mgr | `30–60 days` | Reduce West return rate from `11.7%` → `<5.0%` |
| **P3 · Margin Fix** | **Reprice or prune Tables & Bookcases** (`−$21.2K` combined loss). Add freight surcharges on oversized items and shift mix toward Chairs/Furnishings. | Merchandising | `30–90 days` | Bring Furniture margin from `2.5%` → `≥8.0%` |
| **P4 · Growth** | **Scale high-margin hero SKUs & Q4 readiness** (Copiers, Paper, Accessories) + target B2B **Home Office** segment ahead of Sep–Dec peak (`51.6%` of sales). | Growth & Supply Chain | `60–120 days` | Increase Q4 gross profit by `+15–20%` YoY without extra discounting |

---

## 6. Assumptions & Analytical Limitations
- **Cost-basis assumption:** The Superstore dataset does not explicitly report COGS or freight cost per unit. Sensitivity estimates derive implied COGS as `Sales − Profit` and list price as `Sales / (1 − Discount)`. Real-world price elasticity may differ from modeled scenarios.
- **Returns accounting:** Returned orders are flagged at the Order ID level (not line-item level); actual restocking/salvage value is not provided in the dataset.
- **Geographic scope:** Data covers US retail transactions from `2015-01-03` to `2018-12-30` only; findings should be validated before generalizing to post-2018 inflation or international markets.
