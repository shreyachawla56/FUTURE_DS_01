# 📊 Business Sales Performance Analytics — `FUTURE_DS_01`

![Track](https://img.shields.io/badge/Track-Data%20Science%20%26%20Analytics-1E3A5F?style=flat-square)
![Future Interns](https://img.shields.io/badge/Future%20Interns-Task%201-0D9488?style=flat-square)
![Python](https://img.shields.io/badge/Python-3.13%20%7C%20Pandas%20%7C%20Matplotlib-2563EB?style=flat-square)
![Dashboard](https://img.shields.io/badge/Dashboard-Interactive%20HTML%20%2B%20Chart.js-D97706?style=flat-square)
![Status](https://img.shields.io/badge/Status-Client--Ready-059669?style=flat-square)

An end-to-end **business consulting & sales analytics** project analyzing **$2.30M in US retail revenue** across **9,993 cleaned order lines (2015–2018)** from the **Sample Superstore** dataset. Built for **Future Interns — Data Science & Analytics Track (Task 1)** with a focus on **actionable profit insights**, not just charts.

---

## 🎯 Business Questions Answered
1. **How do sales and profit change over time?** (Growth rate, seasonality, Q4 surge)
2. **Which products drive revenue — and which destroy profit?** (Pareto concentration, heroes vs. bleeders)
3. **Which categories and regions are most profitable?** (Margin traps, state divergence, return spikes)
4. **Why is the business leaking margin?** (The 30%+ discount cliff & pricing sensitivity)
5. **Where should leadership focus next?** (Prioritized 0–120 day executive action plan)

---

## 💡 Headline Business Insights

| Insight | Key Metric | Business Impact |
|---|---|---|
| **1. The Discount Cliff** | `r = −0.864` (Disc vs. Margin) | `1,392` lines discounted `≥30%` lose **`−$135.4K`** (`96.8%` loss rate; `100%` at 50–80% off) |
| **2. Discount-Cap Upside** | Cap discounts at `20%` | Modeled profit lift: **`+$189.8K` to `+$219.2K`** (`12.5%` → `20.1%–20.6%` margin) |
| **3. Furniture Margin Trap** | `32.3%` sales → `6.5%` profit | Furniture margin is **`2.49%`** vs. Tech (`17.40%`) & Office (`17.04%`); Tables lose **`−$17.7K`** |
| **4. West Return Spike** | `11.73%` vs. `2.9%–3.3%` elsewhere | West (Anna Andreadi) returns **climbed yearly**: `9.6%` (2015) → **`13.2%` (2018)** |
| **5. Pareto & Geo Skew** | Top `20%` SKUs = **`76.8%`** sales | CA & NY earn **`52.5%`** of profit; TX/OH/PA/IL/NC lose **`−$78.3K`** combined |
| **6. Seasonality Peak** | Sep–Dec = **`51.6%`** of sales | Nov averages `$88K`/mo (**5.9×** February's `$15K`/mo trough) |

---

## 🖥️ Interactive Executive Dashboard

Open **[`dashboard/index.html`](dashboard/index.html)** directly in any browser (zero server required! Or deploy via **GitHub Pages** for a live URL):

- **6 live KPI cards** cross-filtered by **Year · Region · Category · Segment** (embeds all `9,993` exact line-item records!)
- **5 interactive report tabs**: *Executive Overview · Products & Margins · Regional & Returns · Discount-Cap What-If Simulator · Insights & Action Plan*
- **Searchable, sortable tables** for all 17 sub-categories, 4 regional managers, and 49 states
- **Interactive Discount-Cap Simulator**: adjust max allowed discount (`0%–80%`) and assumed customer volume retention (`50%–100%`) to watch profit lift update instantaneously

---

## 📈 Visual Analysis Previews

### 1. Revenue & Profit Trends (2015–2018)
![Revenue and Profit Trends](charts/01_revenue_profit_trend.png)

### 2. Category Margin Trap & All 17 Sub-Categories
![Category and Sub-Category Profit](charts/02_category_subcategory_profit.png)

### 3. Regional Performance, Return Spike & State Divergence
![Regional Performance](charts/03_regional_performance.png)

### 4. The Discount Cliff (Headline Finding)
![Discount Impact Cliff](charts/04_discount_impact_cliff.png)

### 5. Top Products & Pareto Concentration
![Products and Pareto](charts/05_products_and_pareto.png)

### 6. Customer Segments, Shipping Speed & Monthly Seasonality
![Segment Shipping Seasonality](charts/06_segment_shipping_seasonality.png)

---

## 🧹 Real-World Data Cleaning Highlights
The raw file (`10,800` rows) concatenated **three sheets** inside a single CSV (`Orders`, `People`, and `Returns`):
- Split cleanly into **3 normalized tables**: `superstore_cleaned.csv` (`9,993` lines), `regional_managers.csv` (`4` regions), and `returns_cleaned.csv` (`296` unique returned Order IDs, deduplicated from `800`).
- Imputed **11 missing ZIP codes** for *Burlington, Vermont* (`05401`) and zero-padded all ZIP codes to 5 digits.
- Removed **1 exact duplicate line item** (`US-2015-150119` / `FUR-CH-10002965`, `$281.372`).
- Validated date consistency (`Ship Date ≥ Order Date`) and engineered `Profit Margin %`, `Ship Days`, `Discount Bucket`, `Is Loss`, and `Returned`.

---

## 📁 Repository Structure

```text
FUTURE_DS_01/
├── data/
│   ├── superstore_raw.csv             # Raw concatenated Superstore dataset (10,800 rows)
│   ├── superstore_cleaned.csv         # Cleaned & enriched order lines (9,993 rows)
│   ├── regional_managers.csv          # Normalized regional manager table (4 regions)
│   ├── returns_cleaned.csv            # Deduplicated returned orders (296 Order IDs)
│   └── analysis_summary.json          # Exact computed KPIs, breakdowns & sensitivity model
├── scripts/
│   ├── 01_clean_and_analyze.py        # Data cleaning, normalization & KPI computation
│   ├── 02_deep_dive_stats.py          # Seasonality, West return trend & sensitivity scenarios
│   ├── 03_generate_charts.py          # Generates all 6 publication-grade 260 DPI PNG charts
│   └── 04_build_dashboard.py          # Builds self-contained interactive HTML dashboard
├── charts/                            # 6 executive PNG charts (GitHub & LinkedIn ready)
├── dashboard/
│   └── index.html                     # Zero-server interactive executive BI dashboard
├── reports/
│   └── EXECUTIVE_REPORT.md            # Full client-ready business report & action plan
├── Superstore_Sales_Analysis.ipynb    # Reproducible walkthrough Jupyter Notebook
├── LINKEDIN_POST.md                   # Ready-to-publish LinkedIn showcase post
└── README.md                          # Project documentation
```

---

## ▶️ How to Reproduce

```bash
# 1. Install dependencies (Python 3.10+)
pip install pandas numpy matplotlib seaborn scipy

# 2. Run the full end-to-end pipeline
python scripts/01_clean_and_analyze.py
python scripts/02_deep_dive_stats.py
python scripts/03_generate_charts.py
python scripts/04_build_dashboard.py

# 3. Open dashboard/index.html in any browser
```

---

## 🛠️ Tools & Skills Demonstrated
- **Tools:** Python (`pandas`, `numpy`, `matplotlib`), HTML5/CSS3/JavaScript (`Chart.js`), Jupyter Notebook, Git/GitHub
- **Skills:** Data cleaning & relational normalization · KPI design · Margin & discount diagnostics · Pareto & seasonality analysis · Sensitivity modeling · Executive storytelling

---

## 📚 Full Report & Credits
- 📄 Read the full consulting report: **[`reports/EXECUTIVE_REPORT.md`](reports/EXECUTIVE_REPORT.md)**
- 🌐 Dataset: [Sample Superstore Dataset (Tableau / Kaggle)](https://www.kaggle.com/datasets/vivek468/superstore-dataset-final)
- 🏢 Internship Program: [Future Interns](https://www.linkedin.com/company/future-interns/) — Data Science & Analytics Track (`FUTURE_DS_01`)
