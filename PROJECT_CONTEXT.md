# PROJECT CONTEXT: Afficionado Coffee Roasters (Unified Mentor)

Read this whole file before doing anything. Use ONLY the facts here (or numbers I paste later). Never invent numbers. If you need another number, ask me.

## Who I am
Bhavesh Jaware, Machine Learning Intern at Unified Mentor (Retail Analytics domain). I am a beginner in retail analytics, so write in clear, simple professional English and explain why each part matters.

## Project
"Product Optimization & Revenue Contribution Analysis for Afficionado Coffee Roasters".
Brief: find top and least-selling products, quantify revenue contribution by product and category, measure revenue concentration (Pareto 80/20), support menu simplification.
KPIs: Product Revenue Contribution (%), Product Sales Volume, Category Revenue Share, Revenue Concentration Ratio, Product Efficiency Score (revenue per SKU).
Brief deliverables: research paper, Streamlit dashboard (live analytics), executive summary (the brief says "for government stakeholders", which looks like a template slip, so keep language neutral and non-technical).

## Already done
- 11-page Streamlit dashboard: Executive Summary, Product Performance, Product Scorecard, Category & Type, Pareto & Concentration (with ABC analysis), Menu Matrix, Store Insights, What Sells When, What-if Simulators, Recommendations, Data & Method. Filters: store, category, product type, Top-N slider.
- Research paper (finished).

## Verified facts
**Data:** 149,116 sales lines, year 2025, 3 NYC stores (Astoria, Hell's Kitchen, Lower Manhattan), 80 products (SKUs), 9 categories, 29 product types. Product IDs run 1 to 87 (80 used); each ID maps to exactly one product.
**Revenue:** revenue = transaction_qty x unit_price. Total revenue $698,812; total units 214,470; about $8,735 per SKU.
**Quantity per line:** 1 to 8 (87,159 lines of 1 unit; 58,642 of 2; 3,279 of 3; 36 lines of 4 or more). Unit price $0.80 to $45.00.
**Category share:** Coffee 38.6%, Tea 28.1%, Bakery 11.8%, Drinking Chocolate 10.4%, Coffee beans 5.7%, four smaller categories combined 5.4%. Coffee + Tea is about two-thirds of revenue.
**Top product types:** Barista Espresso 13.1%, Brewed Chai tea 11.0%, Hot chocolate 10.4%, Gourmet brewed coffee 10.0%, Brewed Black tea 6.9%, Brewed herbal tea 6.8%.
**Concentration:** 43 of 80 products are needed to reach 80% of revenue, so the classic 80/20 rule does NOT apply. Top 10 products = 25.4% of revenue. HHI about 173 (a perfectly even menu of 80 products = 125), so the menu is highly diversified. ABC analysis: 43 products in class A (80.5% of revenue), 18 in B (14.8%), 19 in C (4.7%).
**Hero product:** Sustainably Grown Organic Lg (hot chocolate), about $21,150, 3.0% of revenue.
**Volume vs revenue gaps:** Cappuccino Lg is 35th in units but 4th in revenue; Ethiopia Sm is 12th in units but 39th in revenue; Morning Sunrise Chai Rg is 3rd in units but 29th in revenue.
**Efficiency:** Drinking Chocolate earns about $18.1K per SKU vs about $12.9K for Coffee.
**Long tail:** 22 products each earn under 0.5% of revenue (about 6% combined); the bottom 20 products together earn about 5.1%.
**Menu Matrix examples:** Puzzles (high value per sale, less popular): Civet Cat, Chocolate Croissant, Scottish Cream Scone, Jumbo Savory Scone, Almond Croissant. Popular but low value per sale: Earl Grey Rg, Morning Sunrise Chai Rg, Peppermint Rg, Columbian Medium Roast Rg, Traditional Blend Chai Rg.
**Stores:** coffee beans are 7.9% of Hell's Kitchen revenue vs 4.4% in Astoria.
**Time of day:** about 46% of revenue comes from the 7:00 to 11:00 window.
**Scenarios (not forecasts):** removing the weakest 20 products puts at most about 5.1% of revenue at risk (upper bound). Size upsell (10% Small to Regular, 5% Regular to Large) adds about $3,500, roughly 0.5% of revenue.
**Data notes:** no "Balance" column exists in my dataset (the brief lists one); 15 product IDs are recorded at more than one price; 340 transaction IDs are skipped in the sequence (rows still unique); no cost/profit data; no order or customer ID; only year and time of day (no dates).

## Strict rules
- Use only the facts above. Always say profit margin is not available, so conclusions are revenue-based.
- Call simulators "scenarios", never "forecasts".
- Do not claim cross-sell or basket analysis (there is no order ID).
- Work ONE task at a time. After each task, stop and wait for me to say "next".

## Remaining tasks (do in this order)

### TASK 1: Executive summary (one page, about 350 words)
Audience: cafe management and decision-makers, non-technical. Include 4 headline numbers, 3 findings, 3 recommendations with expected impact, and one limitation. No jargon.

### TASK 2: Demo video script (3 minutes)
Scene by scene: what to show on screen and what to say, covering all 11 dashboard pages briefly.

### TASK 3: README.md
Polish my GitHub README: project overview, key findings, features, data notes, how to run locally, how to deploy, folder structure.

### TASK 4: Mentor Q&A prep
Give 12 likely questions a mentor could ask (for example: why is the menu not 80/20, what is HHI, why a median split in the Menu Matrix, what are the limitations) with short, honest answers I can say in my own words.

### TASK 5: Submission checklist
A final checklist for the Unified Mentor "Submit Project" page: files, links, formats, last checks.
