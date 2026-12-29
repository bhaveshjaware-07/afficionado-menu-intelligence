# ☕ Afficionado Coffee Roasters — Menu Intelligence Dashboard

**Product Optimization & Revenue Contribution Analysis**  
Prepared by **Bhavesh Jaware**, Machine Learning Intern · Unified Mentor (Retail Analytics)

---

## Project Overview

This project analyzes full-year 2025 transaction data for **Afficionado Coffee Roasters** across three New York City stores (**Astoria**, **Hell's Kitchen**, and **Lower Manhattan**). It helps cafe management understand which products sell, which products earn, how concentrated revenue is across the menu, and where the menu can be simplified without putting significant revenue at risk.

### Core KPIs Tracked
- **Product Revenue Contribution (%)** — share of total revenue earned by each SKU
- **Product Sales Volume** — total units sold per product
- **Category Revenue Share** — share of revenue by product category and type
- **Revenue Concentration Ratio** — Top-N share, Pareto 80% threshold, and Herfindahl-Hirschman Index (HHI)
- **Product Efficiency Score** — average revenue per SKU

---

## Key Findings (2025 Data)

- **Business Scale:** **$698,812** in total revenue and **214,470** units sold across **149,116** sales lines, spanning **80 products (SKUs)**, **9 categories**, and **29 product types** (about **$8,735** per SKU).
- **Core Revenue Drivers:** **Coffee (38.6%)** and **Tea (28.1%)** generate roughly two-thirds of total revenue, followed by **Bakery (11.8%)**, **Drinking Chocolate (10.4%)**, **Coffee beans (5.7%)**, and four smaller categories combined (**5.4%**).
- **No Classic 80/20 Concentration:** **43 of 80 products** are required to reach 80% of revenue (Top 10 = **25.4%**), and the menu's **HHI is ~173** (compared to **125** for a perfectly even 80-item menu). Revenue is highly diversified rather than concentrated in a few hero items.
- **ABC & Long-Tail Split:** Class A holds **43 products (80.5% of revenue)**, Class B holds **18 (14.8%)**, and Class C holds **19 (4.7%)**. Twenty-two long-tail items each earn under 0.5% (~6% combined), and the bottom 20 together earn about **5.1%**.
- **Volume vs. Revenue Divergence:** *Sustainably Grown Organic Lg* (hot chocolate) is the #1 product (**~$21,150**, **3.0%** of revenue). High volume does not always mean high revenue: *Morning Sunrise Chai Rg* ranks **3rd in units** but **29th in revenue**, while *Cappuccino Lg* ranks **35th in units** yet **4th in revenue**. Drinking Chocolate earns about **$18.1K per SKU** versus **$12.9K** for Coffee.
- **Time & Store Patterns:** About **46%** of revenue occurs in the **7:00–11:00** morning window. Store mix also differs—for example, coffee beans account for **7.9%** of revenue in Hell's Kitchen versus **4.4%** in Astoria.
- **What-If Scenarios (not forecasts):** Removing the weakest 20 products puts at most **~5.1%** of revenue at risk (upper bound). A size-upsell scenario shifting 10% of Small orders to Regular and 5% of Regular orders to Large adds roughly **$3,500** (**~0.5%** of revenue).

---

## Dashboard Features (11 Pages)

Global sidebar filters (**Store location**, **Product category**, **Product type**, and **Top-N slider**) update all pages dynamically.

| Page | Purpose |
|---|---|
| **1. Executive Summary** | Headline KPIs, auto-generated findings, category & store charts, and one-click Markdown brief export |
| **2. Product Performance** | Top/bottom performers, Volume vs. Revenue scatter (rank gaps), and searchable product table with CSV download |
| **3. Product Scorecard** | Single-SKU profile with ranks, ABC/Menu Matrix class, store & hourly charts, and size comparison |
| **4. Category & Type** | Category/type treemap, Product Efficiency Score (revenue per SKU), and store category mix |
| **5. Pareto & Concentration** | Pareto cumulative curve, HHI concentration check, ABC breakdown, and long-tail list |
| **6. Menu Matrix** | Median-split 2×2 quadrant (*Stars, Plowhorses, Puzzles, Dogs*) based on units sold and revenue per unit |
| **7. Store Insights** | Category index heatmap (100 = company average), store-specific recommendations, and top 5 items per store |
| **8. What Sells When** | Hourly revenue curve, peak 4-hour window, daypart category index heatmap, and top sellers by time slot |
| **9. What-if Simulators** | Interactive **scenarios (not forecasts)** for menu trimming, size upsells, and combined net revenue effect |
| **10. Recommendations** | Seven prioritized management actions, store-level expanders, and Markdown/CSV report downloads |
| **11. Data & Method** | Automated validation checks, multi-price SKU audit, methodology steps, and KPI glossary |

---

## Data Notes & Limitations

- **Source file:** `coffee_clean.csv` (149,116 rows, year 2025, `revenue = transaction_qty × unit_price`).
- **Transaction quantities & prices:** Quantities per line range from **1 to 8** (87,159 lines of 1 unit; 58,642 of 2; 3,279 of 3; 36 of 4+). Unit prices range from **$0.80 to $45.00**.
- **ID & schema notes:** Product IDs run 1 to 87 (80 active IDs, 1-to-1 with products); 340 transaction IDs are skipped in the sequence (all rows are unique). Fifteen product IDs appear at more than one unit price. No `Balance` column exists in the supplied dataset.
- **Revenue-only scope (no profit margin):** Cost and profit margin data are not available, so all rankings, Menu Matrix quadrants, and recommendations are strictly **revenue-based**.
- **No order or customer IDs:** Because multi-item baskets and repeat customers are not tracked, cross-sell or basket analysis cannot be performed.
- **No calendar dates:** Only the year (`2025`) and `transaction_time` are present, so daily or seasonal trends are not modeled.

---

## How to Run Locally

```bash
# 1. Clone the repository and enter the project folder
git clone <your-repo-url>
cd afficionado-dashboard

# 2. (Recommended) Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate   # On Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Launch the Streamlit app
streamlit run app.py
```

---

## How to Deploy (Streamlit Community Cloud)

1. Push this repository (`app.py`, `coffee_clean.csv`, `requirements.txt`, `.streamlit/config.toml`, `README.md`) to GitHub.
2. Sign in to [share.streamlit.io](https://share.streamlit.io) and click **New app**.
3. Select your repository, branch, and set **Main file path** to `app.py`.
4. Click **Deploy** — the app will build and host directly from `requirements.txt`.

---

## Folder Structure

```text
afficionado-dashboard/
├── .streamlit/
│   └── config.toml       # Light coffee-inspired Streamlit theme
├── app.py                # 11-page Streamlit Menu Intelligence dashboard
├── coffee_clean.csv      # Cleaned 2025 transaction dataset (149,116 rows)
├── requirements.txt      # Python dependencies (streamlit, pandas, numpy, plotly)
└── README.md             # Project documentation
```
