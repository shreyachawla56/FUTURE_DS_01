# Ready-to-Post LinkedIn Showcase (`FUTURE_DS_01`)

> **Tip:** Attach the 6 PNGs from `charts/` (as a PDF/image carousel) OR record a quick 30-second screen recording clicking filters and the Discount-Cap Simulator in `dashboard/index.html`! Remember to tag **@Future Interns** and add your live GitHub & GitHub Pages links.

---

### Post Copy (Copy & Paste)

I just completed **Task 1 (Business Sales Performance Analytics)** as part of my **Data Science & Analytics Internship** with **@Future Interns**! 🚀

Rather than just plotting revenue bars, I approached the **$2.30M Sample Superstore dataset (2015–2018)** like a business consultant: *Where is the business actually making money — and where is profit quietly leaking away?*

🔍 **Data Cleaning Surprise:**  
The raw CSV (10,800 rows) actually had 3 Excel sheets concatenated together (Orders, Regional Managers & Returns). Splitting and normalizing them into relational tables unlocked a hidden operational metric most analyses miss: **return rates by region and manager**. (Plus imputing 11 missing Burlington, VT ZIP codes and removing 1 exact duplicate line item → **9,993 clean order lines**.)

📊 **Top 4 Business Insights:**
1️⃣ **The Discount Cliff (r = −0.864):** Orders with **0% discount** earn **$321K profit (29.5% margin, 0% loss rate)**. Every tier at **30%+ discount loses money** — **1,392 lines (13.9%)** destroyed **−$135.4K** (100% loss rate at 50–80% off!).  
2️⃣ **The Furniture Margin Trap:** Furniture drives **32.3% of sales** but only **6.5% of total profit (2.5% margin)** — dragged down by **Tables (−$17.7K)** and **Bookcases (−$3.5K)**.  
3️⃣ **Hidden Return Spike:** The West region leads profit ($108.4K), yet its return rate (**11.7%**) is nearly **4× higher** than every other region (2.9%–3.3%) — and rose *every year* from **9.6% (2015) → 13.2% (2018)**!  
4️⃣ **Growth & Focus:** Revenue grew at **14.9% CAGR** (Profit **23.5% CAGR**), with **Sep–Dec driving 51.6%** of annual revenue and the **top 20% of SKUs generating 76.8%** of sales.

💡 **Recommended Action:**  
Enforcing a **20% discount cap guardrail** (requiring VP approval above 20%) is modeled to recover **+$190K–$219K in profit** over 4 years, lifting margin from **12.5% to ~20.1%–20.6%** (even under conservative volume-drop assumptions).

🛠️ **What I Built:**
- End-to-end **Python pipeline** (`pandas`, `numpy`, `matplotlib`)
- **6 publication-grade executive charts**
- An **interactive HTML Executive Dashboard** with live cross-filters (Year, Region, Category, Segment) + a **real-time Discount-Cap What-If Simulator** (`Chart.js`)
- Full consulting report & documentation on GitHub

🔗 **GitHub Repo:** `https://github.com/shreyachawla56/FUTURE_DS_01`  
🌐 **Live Dashboard:** `https://shreyachawla56.github.io/FUTURE_DS_01/dashboard/`

Thank you to **@Future Interns** for designing practical, business-first internship tasks! Would love to hear your thoughts or feedback. 👇

#DataAnalytics #DataScience #BusinessAnalytics #PortfolioProject #Python #DataVisualization #FutureInterns #Dashboard #StorytellingWithData

---

### Suggested Carousel Order (if uploading charts as images)
1. `charts/04_discount_impact_cliff.png` *(strongest hook first!)*
2. `charts/01_revenue_profit_trend.png`
3. `charts/02_category_subcategory_profit.png`
4. `charts/03_regional_performance.png`
5. `charts/05_products_and_pareto.png`
6. `charts/06_segment_shipping_seasonality.png`
7. *(Bonus slide)* Screenshot of `dashboard/index.html` Discount-Cap Simulator tab!
