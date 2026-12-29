
"""
Afficionado Coffee Roasters - Menu Intelligence Dashboard
Product Optimization & Revenue Contribution Analysis (Unified Mentor project)

How the file is organised
  1. Setup, theme and helper functions
  2. Data loading + sidebar filters
  3. Calculations (product table, KPIs, menu classes)
  4. One function per dashboard page
  5. Page routing
"""
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

st.set_page_config(page_title="Afficionado Menu Intelligence", page_icon="☕", layout="wide")

# ============================================================== 1. THEME + HELPERS
PALETTE = ["#6F4E37", "#C08552", "#8C5A3C", "#D9B382", "#4B2E2B",
           "#A47148", "#E6CCB2", "#7F5539", "#B08968"]
CLASS_COLORS = {"Star": "#D4A017", "Plowhorse": "#4F7CAC", "Puzzle": "#8E5572", "Dog": "#9A9A9A"}
CLASS_MEANING = {
    "Star": ("Popular AND high value per sale", "Protect and promote. Never run out of stock."),
    "Plowhorse": ("Popular but low value per sale", "Nudge to bigger sizes or review the price."),
    "Puzzle": ("High value per sale but rarely bought", "Give better menu placement or staff suggestions."),
    "Dog": ("Rarely bought AND low value per sale", "Review for removal or redesign."),
}
DAYPARTS = ["Early (6-8)", "Late morning (9-11)", "Afternoon (12-14)", "Evening (15-20)"]
NICE = {"abc": "ABC class", "product_id": "Product ID", "product_detail": "Product", "product_type": "Type",
        "product_category": "Category", "units": "Units sold", "revenue": "Revenue ($)",
        "share_pct": "Revenue share (%)", "volume_rank": "Volume rank",
        "revenue_rank": "Revenue rank", "rank_gap": "Rank gap",
        "rev_per_unit": "Revenue per unit ($)", "class": "Menu class",
        "cum_share_pct": "Cumulative share (%)"}

st.markdown("""
<style>
.kpi{background:#fff;border:1px solid #EAD9C3;border-left:6px solid #8C5A3C;border-radius:12px;
     padding:14px 16px;box-shadow:0 1px 4px rgba(111,78,55,.12);height:100%}
.kpi .l{font-size:.75rem;color:#7a6252;text-transform:uppercase;letter-spacing:.05em}
.kpi .v{font-size:1.65rem;font-weight:700;color:#3B2A20;line-height:1.25}
.kpi .s{font-size:.78rem;color:#9a8574}
.note{background:#FFF4E3;border-left:5px solid #C08552;padding:12px 16px;border-radius:8px;margin:8px 0 14px 0}
.tip{background:#EEF5EA;border-left:5px solid #6A994E;padding:12px 16px;border-radius:8px;margin:8px 0 14px 0}
.warn{background:#FDECEA;border-left:5px solid #C0392B;padding:12px 16px;border-radius:8px;margin:8px 0 14px 0}
.card{background:#fff;border:1px solid #EAD9C3;border-radius:12px;padding:14px 18px;margin-bottom:12px}
</style>
""", unsafe_allow_html=True)


def money(x):
    return f"${x:,.0f}"


def kpi(col, label, value, sub=""):
    col.markdown(f'<div class="kpi"><div class="l">{label}</div><div class="v">{value}</div>'
                 f'<div class="s">{sub}</div></div>', unsafe_allow_html=True)


def box(text, kind="note"):
    st.markdown(f'<div class="{kind}">{text}</div>', unsafe_allow_html=True)


def style(fig, h=420):
    fig.update_layout(template="plotly_white", height=h, colorway=PALETTE,
                      margin=dict(l=10, r=10, t=55, b=10), legend_title_text="")
    return fig


def table(d, cols, name, height=None):
    """Show a friendly table + CSV download button."""
    shown = d[cols].rename(columns=NICE).round(2)
    extra = {"height": height} if height else {}   # newer Streamlit rejects height=None
    st.dataframe(shown, hide_index=True, **extra)
    st.download_button("⬇ Download this table (CSV)", shown.to_csv(index=False).encode(),
                       file_name=f"{name}.csv", mime="text/csv", key=f"dl_{name}")


# ============================================================== 2. DATA + FILTERS
@st.cache_data
def load():
    here = Path(__file__).parent
    path = here / "coffee_clean.csv"
    if not path.exists():
        path = here / "data" / "coffee_clean.csv"
    d = pd.read_csv(path)
    d["size"] = d["product_detail"].str.extract(r"\s(Sm|Rg|Lg)$")[0]
    d["base_item"] = d["product_detail"].str.replace(r"\s(Sm|Rg|Lg)$", "", regex=True)
    d["hour"] = d["transaction_time"].str.split(":").str[0].astype(int)
    d["daypart"] = pd.cut(d["hour"], [0, 9, 12, 15, 24], labels=DAYPARTS, right=False).astype(str)
    return d


raw = load()
CAT_COLORS = {c: PALETTE[i % len(PALETTE)] for i, c in enumerate(sorted(raw.product_category.unique()))}

st.sidebar.title("☕ Menu Intelligence")
st.sidebar.caption("Afficionado Coffee Roasters · 2025 sales")
PAGE_NAMES = ["🏠 Executive Summary", "🏆 Product Performance", "🔍 Product Scorecard",
              "🗂️ Category & Type", "📈 Pareto & Concentration", "🧭 Menu Matrix",
              "🏪 Store Insights", "⏰ What Sells When", "🧪 What-if Simulators",
              "✅ Recommendations", "🛠️ Data & Method"]
choice = st.sidebar.radio("Go to page", PAGE_NAMES)
st.sidebar.markdown("---")
st.sidebar.subheader("Filters")
all_stores = sorted(raw.store_location.unique())
stores = st.sidebar.multiselect("Store location", all_stores, default=all_stores)
all_cats = sorted(raw.product_category.unique())
cats = st.sidebar.multiselect("Product category", all_cats, default=all_cats)
types_avail = sorted(raw[raw.product_category.isin(cats)].product_type.unique())
types = st.sidebar.multiselect("Product type", types_avail, default=types_avail)
top_n = st.sidebar.slider("Top-N products", 5, 30, 10)
st.sidebar.markdown("---")
st.sidebar.caption("Prepared by Bhavesh Jaware · Unified Mentor Internship")

df = raw[raw.store_location.isin(stores) & raw.product_category.isin(cats) & raw.product_type.isin(types)]
if df.empty:
    st.warning("No data for the selected filters. Please widen the filters in the sidebar.")
    st.stop()

# ============================================================== 3. CALCULATIONS
total_rev = df.revenue.sum()
total_units = int(df.transaction_qty.sum())


def build_products(d):
    p = (d.groupby(["product_id", "product_category", "product_type", "product_detail"])
           .agg(revenue=("revenue", "sum"), units=("transaction_qty", "sum")).reset_index())
    p["share_pct"] = p.revenue / p.revenue.sum() * 100
    p["volume_rank"] = p.units.rank(ascending=False, method="min").astype(int)
    p["revenue_rank"] = p.revenue.rank(ascending=False, method="min").astype(int)
    # Positive gap = earns MORE than its popularity suggests ("hidden earner")
    p["rank_gap"] = p.volume_rank - p.revenue_rank
    p["rev_per_unit"] = p.revenue / p.units
    p = p.sort_values("revenue", ascending=False).reset_index(drop=True)
    p["cum_share_pct"] = p.share_pct.cumsum()
    prev = p.cum_share_pct - p.share_pct   # ABC: A delivers the first 80%, B the next 15%, C the last 5%
    p["abc"] = np.where(prev < 80, "A", np.where(prev < 95, "B", "C"))
    mu, mp = p.units.median(), p.rev_per_unit.median()

    def klass(r):
        if r.units >= mu and r.rev_per_unit >= mp:
            return "Star"
        if r.units >= mu:
            return "Plowhorse"
        if r.rev_per_unit >= mp:
            return "Puzzle"
        return "Dog"

    p["class"] = p.apply(klass, axis=1)
    return p, mu, mp


prod, med_units, med_rpu = build_products(df)
n_sku = len(prod)
hhi = float(((prod.share_pct / 100) ** 2).sum() * 10000)
n80 = int(min((prod.cum_share_pct < 80).sum() + 1, n_sku))
tail = prod[prod.share_pct < 0.5]
cat_rev = df.groupby("product_category").revenue.sum().sort_values(ascending=False)


def store_recommendations():
    """Compare every store's category mix with the all-store average (uses category/type filters only)."""
    dfs = raw[raw.product_category.isin(cats) & raw.product_type.isin(types)]
    mix = dfs.pivot_table(index="product_category", columns="store_location",
                          values="revenue", aggfunc="sum").fillna(0)
    share = mix / mix.sum() * 100
    overall = dfs.groupby("product_category").revenue.sum()
    overall = overall / overall.sum() * 100
    index = share.div(overall, axis=0) * 100
    recs = {}
    for s in share.columns:
        lines = []
        strong = index[s][(index[s] >= 130) & (overall >= 1)].sort_values(ascending=False).head(3)
        weak = index[s][(index[s] <= 70) & (overall >= 1)].sort_values().head(3)
        for c in strong.index:
            lines.append(f"**Strength – {c}:** {share.loc[c, s]:.1f}% of this store's revenue vs "
                         f"{overall[c]:.1f}% overall. Feature it more prominently here.")
        for c in weak.index:
            lines.append(f"**Gap – {c}:** only {share.loc[c, s]:.1f}% vs {overall[c]:.1f}% overall. "
                         f"Test a promotion or better display.")
        recs[s] = lines or ["This store's mix is very close to the company average."]
    return dfs, share, index, recs


def peak_window(w=4):
    """Best consecutive-hours window by revenue -> (start_hour, end_hour, share %)."""
    s = df.groupby("hour").revenue.sum()
    s = s.reindex(range(int(s.index.min()), int(s.index.max()) + 1), fill_value=0)
    w = min(w, len(s))
    roll = s.rolling(w).sum().dropna()
    end = int(roll.idxmax())
    return end - w + 1, end, float(roll.max() / total_rev * 100)


def findings():
    """Auto-written key findings (used on the Executive Summary page and in the download)."""
    hero = prod.iloc[0]
    items = []
    if len(cat_rev) >= 2:
        items.append(f"**{cat_rev.index[0]}** and **{cat_rev.index[1]}** together bring in "
                     f"**{cat_rev.head(2).sum() / total_rev * 100:.0f}%** of revenue, so the business depends heavily on them.")
    items.append(f"**{n80} of {n_sku} products** ({n80 / n_sku * 100:.0f}%) are needed to reach 80% of revenue. "
                 f"The menu is {'spread out (not a classic 80/20 pattern)' if n80 / n_sku > 0.35 else 'concentrated in a few products'}.")
    items.append(f"The #1 product is **{hero.product_detail}** ({hero.product_type}) with "
                 f"**{money(hero.revenue)}**, {hero.share_pct:.1f}% of revenue.")
    hid = prod.head(20).sort_values("rank_gap", ascending=False).iloc[0]
    if hid.rank_gap >= 10:
        items.append(f"**Hidden earner:** {hid.product_detail} is #{int(hid.volume_rank)} in units but "
                     f"#{int(hid.revenue_rank)} in revenue. It earns far more than its popularity suggests.")
    busy_pool = prod[prod.volume_rank <= 20]
    if len(busy_pool):
        bz = busy_pool.sort_values("rank_gap").iloc[0]
        if bz.rank_gap <= -10:
            items.append(f"**Busy but cheap:** {bz.product_detail} is #{int(bz.volume_rank)} in units but only "
                         f"#{int(bz.revenue_rank)} in revenue. Staff work hard for modest return.")
    items.append(f"**Long tail:** {len(tail)} products each earn under 0.5% of revenue and together make only "
                 f"**{tail.share_pct.sum():.1f}%**.")
    a, b, sh = peak_window()
    items.append(f"**Peak window:** {a}:00 to {b + 1}:00 brings **{sh:.0f}%** of revenue in just 4 hours.")
    return items


def rec_steps():
    """Data-driven recommendations (used on the Recommendations page and in the download)."""
    stars = prod[prod["class"] == "Star"].head(5)
    puzzles = prod[prod["class"] == "Puzzle"].sort_values("revenue", ascending=False).head(5)
    busy = prod[prod.rank_gap <= -10].sort_values("units", ascending=False).head(5)
    risk = tail.revenue.sum() / total_rev * 100
    n_price = int((raw.groupby("product_id").unit_price.nunique() > 1).sum())
    a, b, sh = peak_window()

    def names(d):
        return ", ".join(d.product_detail) if len(d) else "none under the current filters"

    return [
        ("1. Protect the hero products",
         f"Top Stars: {names(stars)}. Keep them always in stock, near the till and in promotions. "
         f"The top 5 products alone make {prod.share_pct.head(5).sum():.1f}% of revenue."),
        ("2. Give the Puzzles more visibility",
         f"{names(puzzles)} earn a lot per sale but are bought less often than average. Better menu placement, "
         "staff suggestions or a trial promotion could grow their volume."),
        ("3. Fix the busy-but-cheap items",
         f"{names(busy)} are popular but earn little per sale. Nudge customers to larger sizes or review pricing."),
        ("4. Simplify the long tail",
         f"{len(tail)} products earn under 0.5% each ({risk:.1f}% combined). Review them for removal or redesign. "
         "That cuts menu clutter with limited revenue at risk (upper bound)."),
        ("5. Staff and stock for the rush",
         f"{a}:00 to {b + 1}:00 brings {sh:.0f}% of revenue. Schedule the strongest team and pre-stock the "
         "top sellers for this window (see What Sells When)."),
        ("6. Tailor each store's menu",
         "Feature each store's over-performing categories (see Store Insights) and test promotions where it lags."),
        ("7. Clean the data at source",
         f"{n_price} products are recorded at more than one price. Standardising prices will make future "
         "analysis more reliable."),
    ]


def report_md():
    """One-click executive brief in Markdown (paste into Word/Docs)."""
    _, _, _, recs = store_recommendations()
    L = ["# Afficionado Coffee Roasters: Executive Brief", "",
         f"Scope: {len(stores)} store(s), {df.product_category.nunique()} categories, {n_sku} products.", "",
         "## Headline numbers",
         f"- Total revenue: {money(total_rev)}",
         f"- Units sold: {total_units:,}",
         f"- Revenue per SKU: {money(total_rev / n_sku)}",
         f"- Products needed for 80% of revenue: {n80} of {n_sku}",
         f"- Concentration (HHI): {hhi:,.0f}", "", "## Key findings"]
    L += [f"- {t}" for t in findings()]
    L += ["", "## Recommendations"]
    L += [f"- **{t}** {x}" for t, x in rec_steps()]
    L += ["", "## Store-specific actions"]
    for s, lines in recs.items():
        L.append(f"### {s}")
        L += [f"- {ln}" for ln in lines]
    L += ["", "## Limitations",
          "- No cost/profit data, so analysis is revenue-based.",
          "- Simulators are scenarios, not forecasts.",
          "- Data covers 2025 sales only and has no order or customer IDs."]
    return "\n".join(L)


# ============================================================== 4. PAGES
def page_overview():
    st.title("☕ Afficionado Coffee Roasters — Menu Intelligence")
    st.caption("Which products sell, which products earn, and what the menu should do about it.")
    c = st.columns(5)
    kpi(c[0], "Total revenue", money(total_rev), f"{len(stores)} store(s) selected")
    kpi(c[1], "Units sold", f"{total_units:,}", f"{len(df):,} sales lines")
    kpi(c[2], "Products (SKUs)", n_sku, f"{df.product_category.nunique()} categories")
    kpi(c[3], f"Top-{top_n} revenue share", f"{prod.share_pct.head(top_n).sum():.1f}%", "Revenue concentration")
    kpi(c[4], "Revenue per SKU", money(total_rev / n_sku), "Product efficiency")

    st.subheader("🔑 Key findings (auto-generated from the filtered data)")
    for t in findings():
        st.markdown(f"- {t}")
    st.download_button("📄 Download executive brief (Markdown)", report_md().encode(),
                       file_name="executive_brief.md", mime="text/markdown", key="dl_brief")

    left, right = st.columns(2)
    cdf = cat_rev.reset_index()
    fig = px.pie(cdf, names="product_category", values="revenue", hole=0.5,
                 color="product_category", color_discrete_map=CAT_COLORS, title="Revenue share by category")
    left.plotly_chart(style(fig, 400))
    sdf = df.groupby("store_location").revenue.sum().reset_index()
    fig = px.bar(sdf, x="store_location", y="revenue", text_auto=".3s", title="Revenue by store")
    fig.update_traces(marker_color=PALETTE[0])
    right.plotly_chart(style(fig, 400))

    with st.expander("📘 New here? How to read this dashboard"):
        st.markdown("""
- **Revenue** = quantity × unit price for every sale line.
- **Volume** = how many units were sold. **Revenue** = how much money they brought in. They are *not* the same thing.
- Use the **sidebar filters** (store, category, type, Top-N) and every page updates.
- Pages go in a logical story: *What happened → Who drives it → How risky is it → What should we do.*
- The **✅ Recommendations** page turns the numbers into actions for café management.
        """)


def page_products():
    st.header("🏆 Product Performance")
    box("**What this shows:** which products sell the most units, which earn the most money, and where those two lists disagree.")
    t1, t2, t3, t4 = st.tabs(["Top sellers", "Bottom performers", "Volume vs Revenue", "Full table"])
    with t1:
        a, b = st.columns(2)
        d = prod.head(top_n).sort_values("revenue")
        fig = px.bar(d, x="revenue", y="product_detail", color="product_category", orientation="h",
                     color_discrete_map=CAT_COLORS, title=f"Top {top_n} by revenue ($)")
        a.plotly_chart(style(fig, 90 + 32 * top_n))
        d = prod.sort_values("units", ascending=False).head(top_n).sort_values("units")
        fig = px.bar(d, x="units", y="product_detail", color="product_category", orientation="h",
                     color_discrete_map=CAT_COLORS, title=f"Top {top_n} by units sold")
        b.plotly_chart(style(fig, 90 + 32 * top_n))
    with t2:
        d = prod.tail(top_n).sort_values("revenue", ascending=False)
        fig = px.bar(d, x="product_detail", y="revenue", color="product_category",
                     color_discrete_map=CAT_COLORS, title=f"Bottom {top_n} products by revenue ($)")
        st.plotly_chart(style(fig, 380))
        box(f"These {top_n} products together earn only <b>{d.share_pct.sum():.2f}%</b> of revenue. "
            "They are the first candidates for review, redesign or removal.", "tip")
        table(d, ["product_detail", "product_type", "product_category", "units", "revenue", "share_pct",
                  "volume_rank", "revenue_rank"], "bottom_products")
    with t3:
        box("Each dot is a product. Dots **above the trend** earn more than their popularity suggests. "
            "A big <b>rank gap</b> (volume rank − revenue rank) flags products where popularity and money disagree.")
        fig = px.scatter(prod, x="units", y="revenue", color="product_category", hover_name="product_detail",
                         color_discrete_map=CAT_COLORS, size="rev_per_unit",
                         labels={"units": "Units sold", "revenue": "Revenue ($)"},
                         title="Popularity vs revenue (bubble size = revenue per unit)")
        st.plotly_chart(style(fig, 480))
        a, b = st.columns(2)
        hid = prod[prod.rank_gap > 0].sort_values("rank_gap", ascending=False).head(8)
        bz = prod[prod.rank_gap < 0].sort_values("rank_gap").head(8)
        a.markdown("**💎 Hidden earners** (revenue rank much better than volume rank)")
        a.dataframe(hid[["product_detail", "volume_rank", "revenue_rank", "rank_gap"]]
                    .rename(columns=NICE), hide_index=True)
        b.markdown("**🐴 Busy but cheap** (popular, but low revenue rank)")
        b.dataframe(bz[["product_detail", "volume_rank", "revenue_rank", "rank_gap"]]
                    .rename(columns=NICE), hide_index=True)
    with t4:
        q = st.text_input("Search a product (e.g. Latte, Chai, Ethiopia)")
        d = prod[prod.product_detail.str.contains(q, case=False, na=False)] if q else prod
        table(d, ["product_id", "product_detail", "product_type", "product_category", "units",
                  "revenue", "share_pct", "volume_rank", "revenue_rank", "rank_gap"], "all_products", 460)


def page_categories():
    st.header("🗂️ Category & Product-Type Performance")
    box("**What this shows:** how revenue is split across categories (Coffee, Tea, Chocolate...) and which product types "
        "inside each category matter most. It answers: <i>how dependent are we on the core categories?</i>")
    ct = df.groupby(["product_category", "product_type"]).revenue.sum().reset_index()
    fig = px.treemap(ct, path=["product_category", "product_type"], values="revenue",
                     color="product_category", color_discrete_map=CAT_COLORS,
                     title="Revenue map: box size = revenue")
    st.plotly_chart(style(fig, 480))
    eff = (df.groupby("product_category").agg(revenue=("revenue", "sum"), skus=("product_id", "nunique"))
             .assign(revenue_per_sku=lambda d: d.revenue / d.skus,
                     share=lambda d: d.revenue / d.revenue.sum() * 100)
             .reset_index().sort_values("revenue_per_sku", ascending=False))
    a, b = st.columns(2)
    fig = px.bar(eff, x="product_category", y="revenue_per_sku", color="product_category",
                 color_discrete_map=CAT_COLORS, title="Product Efficiency Score (revenue per SKU, $)")
    fig.update_layout(showlegend=False)
    a.plotly_chart(style(fig, 400))
    top = eff.iloc[0]
    b.markdown("#### How to read this")
    b.markdown(f"- A **SKU** is one sellable product. Revenue per SKU shows how well each menu slot earns.\n"
               f"- **{top.product_category}** is the most efficient category at **{money(top.revenue_per_sku)}** per SKU.\n"
               f"- Categories with low revenue per SKU may be taking up menu space without earning it.")
    show = eff.rename(columns={"product_category": "Category", "revenue": "Revenue ($)", "skus": "Products",
                               "revenue_per_sku": "Revenue per SKU ($)", "share": "Revenue share (%)"}).round(1)
    b.dataframe(show, hide_index=True)
    mix = df.groupby(["store_location", "product_category"]).revenue.sum().reset_index()
    mix["share"] = mix.revenue / mix.groupby("store_location").revenue.transform("sum") * 100
    fig = px.bar(mix, x="store_location", y="share", color="product_category", color_discrete_map=CAT_COLORS,
                 title="Category mix by store (% of store revenue)")
    st.plotly_chart(style(fig, 420))


def page_pareto():
    st.header("📈 Pareto & Revenue Concentration")
    box("**What this shows:** whether a few products carry the business (the 80/20 rule) or revenue is spread widely. "
        "The more concentrated the menu, the higher the risk if a hero product fails.")
    p = prod.assign(rank=np.arange(1, n_sku + 1))
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(go.Bar(x=p["rank"], y=p["revenue"], name="Revenue ($)", marker_color=PALETTE[0],
                         customdata=p["product_detail"],
                         hovertemplate="%{customdata}<br>$%{y:,.0f}<extra></extra>"), secondary_y=False)
    fig.add_trace(go.Scatter(x=p["rank"], y=p["cum_share_pct"], name="Cumulative share (%)",
                             mode="lines+markers", line=dict(color="#D4A017")), secondary_y=True)
    fig.add_trace(go.Scatter(x=[1, n_sku], y=[80, 80], name="80% line", mode="lines",
                             line=dict(dash="dash", color="grey")), secondary_y=True)
    fig.update_yaxes(title_text="Revenue ($)", secondary_y=False)
    fig.update_yaxes(title_text="Cumulative share (%)", range=[0, 105], secondary_y=True)
    fig.update_xaxes(title_text="Products ranked by revenue (1 = best)")
    fig.update_layout(title="Pareto curve")
    st.plotly_chart(style(fig, 460))
    c = st.columns(5)
    kpi(c[0], "Products for 80% of revenue", f"{n80} / {n_sku}", f"{n80 / n_sku * 100:.0f}% of the menu")
    kpi(c[1], "Top-5 share", f"{prod.share_pct.head(5).sum():.1f}%", "Revenue anchors")
    kpi(c[2], "Top-10 share", f"{prod.share_pct.head(10).sum():.1f}%", "")
    kpi(c[3], "HHI (concentration)", f"{hhi:,.0f}", f"Perfectly even = {10000 / n_sku:,.0f}")
    kpi(c[4], "Long-tail products", len(tail), f"{tail.share_pct.sum():.1f}% of revenue")
    verdict = ("**diversified** (low risk): no single product or small group controls revenue."
               if hhi < 1500 else "**concentrated** (higher risk): a few products control revenue.")
    box(f"<b>Reading the numbers:</b> HHI measures concentration. Below ~1,500 is considered diversified, and your menu "
        f"scores {hhi:,.0f}, so it is {verdict} Because it takes {n80} of {n_sku} products to reach 80%, "
        "the classic 80/20 rule does <b>not</b> apply to this menu.", "tip")
    st.markdown("#### 🅰️ ABC analysis")
    abc = (prod.groupby("abc").agg(Products=("product_id", "count"), Revenue=("revenue", "sum"))
               .reindex(["A", "B", "C"]).fillna(0).reset_index())
    abc["Revenue share (%)"] = abc.Revenue / total_rev * 100
    x1, x2 = st.columns(2)
    fig = px.bar(abc, x="abc", y="Products", text="Products", color="abc", title="Products in each ABC class",
                 color_discrete_map={"A": "#6F4E37", "B": "#C08552", "C": "#D9B382"})
    fig.update_layout(showlegend=False, xaxis_title="ABC class")
    x1.plotly_chart(style(fig, 320))
    x2.dataframe(abc.rename(columns={"abc": "Class", "Revenue": "Revenue ($)"}).round(1), hide_index=True)
    x2.markdown("**A** = products delivering the first 80% of revenue (protect). **B** = the next 15% (maintain). "
                "**C** = the last 5% (review).")
    a, b = st.columns(2)
    a.markdown("#### 🏛️ Revenue anchors (top 10)")
    a.dataframe(prod.head(10)[["product_detail", "product_type", "revenue", "share_pct"]]
                .rename(columns=NICE).round(2), hide_index=True)
    b.markdown("#### 🌾 Long-tail products (under 0.5% share)")
    b.dataframe(tail[["product_detail", "product_type", "revenue", "share_pct"]]
                .rename(columns=NICE).round(2), hide_index=True)


def page_matrix():
    st.header("🧭 Menu Matrix: Stars, Plowhorses, Puzzles & Dogs")
    box("**What this shows:** every product placed by <b>popularity</b> (units sold, left to right) and "
        "<b>value per sale</b> (revenue per unit, bottom to top). The dashed lines are the medians. "
        "This is a classic menu-engineering tool. <i>Profit margin is not in the data, so revenue per unit is used.</i>")
    counts = prod["class"].value_counts()
    c = st.columns(4)
    for i, k in enumerate(["Star", "Plowhorse", "Puzzle", "Dog"]):
        kpi(c[i], f"{k}s" if k != "Dog" else "Dogs", int(counts.get(k, 0)), CLASS_MEANING[k][0])
    fig = px.scatter(prod, x="units", y="rev_per_unit", color="class", color_discrete_map=CLASS_COLORS,
                     hover_name="product_detail", hover_data={"revenue": ":,.0f", "units": True},
                     labels={"units": "Units sold (popularity)", "rev_per_unit": "Revenue per unit $ (value)"})
    fig.add_vline(x=med_units, line_dash="dash", line_color="grey")
    fig.add_hline(y=med_rpu, line_dash="dash", line_color="grey")
    for txt, x, y in [("⭐ STARS", 0.98, 0.98), ("🐴 PLOWHORSES", 0.98, 0.02),
                      ("❓ PUZZLES", 0.02, 0.98), ("🐕 DOGS", 0.02, 0.02)]:
        fig.add_annotation(text=txt, xref="paper", yref="paper", x=x, y=y, showarrow=False,
                           xanchor="right" if x > 0.5 else "left", yanchor="top" if y > 0.5 else "bottom",
                           font=dict(size=13, color="#7a6252"))
    fig.update_layout(title="Menu Matrix")
    st.plotly_chart(style(fig, 500))
    st.markdown("#### What to do with each group")
    for k in ["Star", "Plowhorse", "Puzzle", "Dog"]:
        st.markdown(f"- **{k}** — {CLASS_MEANING[k][0]}. → {CLASS_MEANING[k][1]}")
    pick = st.selectbox("Show products in group", ["Star", "Plowhorse", "Puzzle", "Dog"])
    table(prod[prod["class"] == pick], ["product_detail", "product_category", "units", "revenue",
                                        "rev_per_unit", "share_pct"], f"matrix_{pick.lower()}", 380)


def page_stores():
    st.header("🏪 Store Insights")
    dfs, share, index, recs = store_recommendations()
    box("**What this shows:** how each store's category mix differs from the company average. "
        "An index of <b>130</b> means the store sells 30% more of that category (as a share of its revenue) than average; "
        "<b>70</b> means 30% less. <i>This page uses the category/type filters but always compares all stores.</i>")
    fig = px.imshow(index.round(0), text_auto=".0f", aspect="auto", color_continuous_scale="BrBG",
                    color_continuous_midpoint=100, labels=dict(color="Index"),
                    title="Category index by store (100 = company average)")
    st.plotly_chart(style(fig, 440))
    st.markdown("#### Store-specific menu recommendations")
    cols = st.columns(len(recs))
    for col, (s, lines) in zip(cols, recs.items()):
        col.markdown(f"##### {s}")
        for ln in lines:
            col.markdown(f"- {ln}")
    st.markdown("#### Top 5 products per store (by revenue)")
    cols = st.columns(share.shape[1])
    for col, s in zip(cols, share.columns):
        t = (dfs[dfs.store_location == s].groupby("product_detail").revenue.sum()
             .nlargest(5).reset_index().rename(columns={"product_detail": "Product", "revenue": "Revenue ($)"}))
        col.markdown(f"**{s}**")
        col.dataframe(t.round(0), hide_index=True)


def page_simulators():
    st.header("🧪 What-if Simulators")
    box("These are <b>scenarios, not forecasts</b>. They show the size of an opportunity or risk so management "
        "can decide, using today's sales as the base.", "warn")
    st.subheader("1️⃣ Menu simplification: what if we removed the weakest products?")
    maxn = max(min(40, n_sku - 1), 1)
    n = st.slider("Remove the bottom N products (by revenue)", 0, maxn, min(10, maxn))
    asc = prod.sort_values("revenue")
    lost = asc.head(n).revenue.sum() if n else 0.0
    c = st.columns(3)
    kpi(c[0], "Revenue at risk (max)", money(lost), f"{lost / total_rev * 100:.2f}% of revenue")
    kpi(c[1], "Products left on menu", n_sku - n, f"from {n_sku}")
    kpi(c[2], "Menu reduced by", f"{n / n_sku * 100:.0f}%", "simpler for staff & customers")
    curve = pd.DataFrame({"Products removed": np.arange(1, n_sku + 1),
                          "Revenue at risk (%)": asc.revenue.cumsum().values / total_rev * 100})
    fig = px.line(curve, x="Products removed", y="Revenue at risk (%)", title="Revenue at risk as the menu shrinks")
    fig.update_traces(line_color=PALETTE[0])
    st.plotly_chart(style(fig, 340))
    gone = asc.head(n)
    if n:
        emptied = set(prod.product_category) - set(prod[~prod.product_id.isin(gone.product_id)].product_category)
        if emptied:
            box(f"⚠️ This would remove the whole category: <b>{', '.join(sorted(emptied))}</b>.", "warn")
        box("The figure is an <b>upper bound</b>: many customers would switch to another item rather than leave.", "tip")
        with st.expander("See the products that would be removed"):
            table(gone, ["product_detail", "product_category", "units", "revenue", "share_pct"], "removed_products")

    st.subheader("2️⃣ Size upsell: what if customers chose bigger sizes?")
    s1 = st.slider("Move this % of Small orders up to Regular", 0, 30, 10) / 100
    s2 = st.slider("Move this % of Regular orders up to Large", 0, 30, 5) / 100
    sized = df.dropna(subset=["size"])
    g = (sized.groupby(["base_item", "size"]).agg(units=("transaction_qty", "sum"),
                                                   price=("unit_price", "mean")).reset_index())
    if g.empty:
        st.info("No sized drinks in the current filter selection.")
        return
    pu = g.pivot(index="base_item", columns="size", values="units")
    pp = g.pivot(index="base_item", columns="size", values="price")
    gain = pd.Series(0.0, index=pu.index)
    for a, b, pct in [("Sm", "Rg", s1), ("Rg", "Lg", s2)]:
        if a in pu.columns and b in pu.columns:
            gain = gain.add((pu[a] * pct * (pp[b] - pp[a])).fillna(0), fill_value=0)
    gtot = float(gain.sum())
    c = st.columns(2)
    kpi(c[0], "Estimated extra revenue", money(gtot), f"{gtot / total_rev * 100:.2f}% of revenue")
    kpi(c[1], "Drinks included", int((gain != 0).sum()), "items sold in 2+ sizes")
    top = gain.sort_values(ascending=False).head(8).reset_index()
    top.columns = ["Drink", "Extra revenue ($)"]
    fig = px.bar(top.sort_values("Extra revenue ($)"), x="Extra revenue ($)", y="Drink", orientation="h",
                 title="Drinks with the biggest upsell opportunity")
    fig.update_traces(marker_color=PALETTE[1])
    st.plotly_chart(style(fig, 360))

    st.subheader("3️⃣ Combined optimization plan")
    recapture = st.slider("Share of removed-product sales recaptured by other items", 0, 100, 50) / 100
    net_loss = lost * (1 - recapture)
    net = gtot - net_loss
    c = st.columns(3)
    kpi(c[0], "Size-upsell gain", money(gtot), "from scenario 2")
    kpi(c[1], "Net loss from removals", money(net_loss), f"{recapture * 100:.0f}% recaptured")
    kpi(c[2], "Net effect on revenue", f"{'+' if net >= 0 else '-'}{money(abs(net))}", f"{net / total_rev * 100:+.2f}% of revenue")
    box("Combining the two scenarios shows whether simplifying the menu <b>and</b> upselling sizes leaves revenue "
        "better or worse off. The simplification also saves staff time and cost, which is not counted here.", "tip")


def page_recommendations():
    st.header("✅ Recommendations for Café Management")
    box("Every recommendation below is generated from the <b>currently filtered data</b>, so it updates with the sidebar. "
        "Limitation: there is no cost/profit data, so decisions are based on revenue, not margin.")
    steps = rec_steps()
    for title, text in steps:
        st.markdown(f'<div class="card"><b>{title}</b><br>{text}</div>', unsafe_allow_html=True)
    st.subheader("Store-specific actions")
    _, _, _, recs = store_recommendations()
    for s, lines in recs.items():
        with st.expander(f"🏪 {s}"):
            for ln in lines:
                st.markdown(f"- {ln}")
    st.download_button("📄 Download executive brief (Markdown)", report_md().encode(),
                       file_name="executive_brief.md", mime="text/markdown", key="dl_brief2")
    st.download_button("⬇ Download full product analysis (CSV)",
                       prod.rename(columns=NICE).round(2).to_csv(index=False).encode(),
                       file_name="product_analysis.csv", mime="text/csv", key="dl_full")


def page_method():
    st.header("🛠️ Data Quality & Methodology")
    st.subheader("Data validation checks")
    checks = pd.DataFrame({
        "Check": ["Rows loaded", "Missing values", "Duplicate transaction IDs", "Quantity always positive",
                  "Quantity range", "Prices always positive", "Years in data", "Number of products"],
        "Result": [f"{len(raw):,}", int(raw.isna().sum().sum()), int(raw.transaction_id.duplicated().sum()),
                   "Yes" if raw.transaction_qty.min() > 0 else "No",
                   f"{raw.transaction_qty.min()} to {raw.transaction_qty.max()}",
                   "Yes" if raw.unit_price.min() > 0 else "No",
                   ", ".join(map(str, raw.year.unique())), raw.product_id.nunique()]})
    st.dataframe(checks.astype(str), hide_index=True)
    pv = raw.groupby(["product_id", "product_detail"]).unit_price.agg(
        prices_seen="nunique", lowest="min", highest="max").reset_index()
    pv = pv[pv.prices_seen > 1].sort_values("prices_seen", ascending=False)
    st.markdown(f"**⚠️ {len(pv)} products are sold at more than one unit price** (possible price changes or entry errors):")
    st.dataframe(pv.rename(columns={"product_id": "Product ID", "product_detail": "Product"}), hide_index=True)
    box("The project brief lists a <b>Balance</b> column, but it is not in the supplied dataset, and it is not needed "
        "for product analysis.")
    st.subheader("Methodology")
    st.markdown("""
1. **Validate** the data (IDs, prices, quantities, duplicates).
2. **Revenue** = transaction_qty × unit_price, summed by product, type and category.
3. **Popularity** = total units per product, ranked.
4. **Revenue share (%)** = product revenue ÷ total revenue × 100; compare volume rank with revenue rank.
5. **Category & type** performance and revenue per SKU.
6. **Pareto / HHI** for concentration; long tail = products under 0.5% share.
7. **Menu Matrix** (median split of units and revenue per unit) and **what-if scenarios**.
    """)
    st.subheader("KPI definitions & glossary")
    st.markdown("""
| Term | Meaning |
|---|---|
| Product Revenue Contribution (%) | A product's share of total revenue |
| Product Sales Volume | Units sold, a popularity measure |
| Category Revenue Share | A category's share of revenue (business dependency) |
| Revenue Concentration Ratio | Share held by the top-N products; also HHI (lower = more spread out) |
| Product Efficiency Score | Revenue per SKU |
| SKU | One sellable product variant |
| Pareto (80/20) | The idea that a small share of items drives most results |
| Rank gap | Volume rank − revenue rank (positive = hidden earner) |
| Star / Plowhorse / Puzzle / Dog | Menu-engineering classes (see Menu Matrix page) |
    """)


def page_scorecard():
    st.header("🔍 Product Scorecard")
    box("**What this shows:** a one-page profile of any single product: how it ranks, where it sells, when it sells, "
        "and how it compares with similar items. Pick a product from the list.")
    label = {r.product_id: f"{r.product_detail} · {r.product_type}" for r in prod.itertuples()}
    pid = st.selectbox("Choose a product", prod.product_id.tolist(), format_func=lambda i: label[i])
    r = prod[prod.product_id == pid].iloc[0]
    d = df[df.product_id == pid]
    cls = r["class"]
    c = st.columns(5)
    kpi(c[0], "Revenue", money(r.revenue), f"{r.share_pct:.2f}% of total")
    kpi(c[1], "Units sold", f"{int(r.units):,}", f"Volume rank #{int(r.volume_rank)} of {n_sku}")
    kpi(c[2], "Revenue rank", f"#{int(r.revenue_rank)}", f"Rank gap {int(r.rank_gap):+d}")
    kpi(c[3], "Menu class", cls, CLASS_MEANING[cls][0])
    kpi(c[4], "ABC class", r.abc, {"A": "Core revenue", "B": "Supporting", "C": "Tail"}[r.abc])
    cat_med = prod[prod.product_category == r.product_category].rev_per_unit.median()
    diff = (r.rev_per_unit / cat_med - 1) * 100
    box(f"<b>Verdict:</b> {cls}. {CLASS_MEANING[cls][1]} It earns <b>${r.rev_per_unit:.2f} per unit</b>, "
        f"{abs(diff):.0f}% {'above' if diff >= 0 else 'below'} the median for {r.product_category} (${cat_med:.2f}).", "tip")
    a, b = st.columns(2)
    sd = d.groupby("store_location").revenue.sum().reset_index()
    fig = px.bar(sd, x="store_location", y="revenue", text_auto=".3s", title="Revenue by store")
    fig.update_traces(marker_color=PALETTE[0])
    a.plotly_chart(style(fig, 330))
    hd = d.groupby("hour").transaction_qty.sum().reset_index()
    fig = px.line(hd, x="hour", y="transaction_qty", markers=True, title="Units sold by hour of day",
                  labels={"transaction_qty": "Units", "hour": "Hour"})
    fig.update_traces(line_color=PALETTE[1])
    b.plotly_chart(style(fig, 330))
    dd = prod.assign(Selected=np.where(prod.product_id == pid, "This product", "Other products"))
    fig = px.scatter(dd, x="units", y="rev_per_unit", color="Selected", hover_name="product_detail",
                     color_discrete_map={"This product": "#C0392B", "Other products": "#D9B382"},
                     labels={"units": "Units sold", "rev_per_unit": "Revenue per unit ($)"},
                     title="Where it sits on the Menu Matrix")
    fig.add_vline(x=med_units, line_dash="dash", line_color="grey")
    fig.add_hline(y=med_rpu, line_dash="dash", line_color="grey")
    st.plotly_chart(style(fig, 400))
    base = r.product_detail
    if pd.notna(d["size"].iloc[0]):
        base = d["base_item"].iloc[0]
        sib = (df[df.base_item == base].groupby("size")
                 .agg(Units=("transaction_qty", "sum"), Revenue=("revenue", "sum"), Avg_price=("unit_price", "mean"))
                 .reset_index().rename(columns={"size": "Size", "Avg_price": "Avg price ($)", "Revenue": "Revenue ($)"}))
        if len(sib) > 1:
            st.markdown(f"#### Same drink in other sizes: {base}")
            st.dataframe(sib.round(2), hide_index=True)


def page_when():
    st.header("⏰ What Sells When")
    box("**What this shows:** how revenue moves through the day and which categories over- or under-perform at "
        "different times. Use it for staffing, stock preparation and timed promotions.")
    hr = df.groupby("hour").agg(revenue=("revenue", "sum"), units=("transaction_qty", "sum")).reset_index()
    peak = hr.loc[hr.revenue.idxmax()]
    a, b, sh = peak_window()
    c = st.columns(3)
    kpi(c[0], "Busiest hour", f"{int(peak.hour)}:00", f"{money(peak.revenue)} revenue")
    kpi(c[1], "Peak 4-hour window", f"{a}:00 to {b + 1}:00", f"{sh:.0f}% of revenue")
    kpi(c[2], "Quietest hour", f"{int(hr.loc[hr.revenue.idxmin()].hour)}:00",
        f"{money(hr.revenue.min())} revenue")
    fig = px.bar(hr, x="hour", y="revenue", title="Revenue by hour of day ($)",
                 labels={"hour": "Hour of day", "revenue": "Revenue ($)"})
    fig.update_traces(marker_color=PALETTE[0])
    st.plotly_chart(style(fig, 380))
    pv = df.pivot_table(index="daypart", columns="product_category", values="revenue", aggfunc="sum").fillna(0)
    pv = pv.reindex([p for p in DAYPARTS if p in pv.index])
    share = pv.div(pv.sum(axis=1), axis=0) * 100
    overall = pv.sum() / pv.sum().sum() * 100
    index = share.div(overall, axis=1) * 100
    fig = px.imshow(index.round(0), text_auto=".0f", aspect="auto", color_continuous_scale="BrBG",
                    color_continuous_midpoint=100, labels=dict(color="Index"),
                    title="Category index by time of day (100 = average)")
    st.plotly_chart(style(fig, 360))
    st.markdown("#### Timing patterns worth acting on")
    flat = index.stack().reset_index()
    flat.columns = ["daypart", "cat", "idx"]
    flat = flat[flat.cat.map(overall) >= 1]
    shown = 0
    for row in flat.sort_values("idx", ascending=False).head(3).itertuples():
        if row.idx >= 120:
            st.markdown(f"- **{row.cat}** over-indexes in the **{row.daypart}** slot (index {row.idx:.0f}). "
                        "Consider timed bundles or displays then.")
            shown += 1
    for row in flat.sort_values("idx").head(2).itertuples():
        if row.idx <= 80:
            st.markdown(f"- **{row.cat}** under-indexes in the **{row.daypart}** slot (index {row.idx:.0f}). "
                        "A promotion could lift it.")
            shown += 1
    if not shown:
        st.markdown("- The category mix is steady through the day (no strong timing pattern).")
    parts = [p for p in DAYPARTS if p in df.daypart.unique()]
    st.markdown("#### Top 5 products in each time slot")
    for tab, p in zip(st.tabs(parts), parts):
        with tab:
            t = (df[df.daypart == p].groupby(["product_detail", "product_category"]).revenue.sum()
                 .nlargest(5).reset_index()
                 .rename(columns={"product_detail": "Product", "product_category": "Category", "revenue": "Revenue ($)"}))
            st.dataframe(t.round(0), hide_index=True)


# ============================================================== 5. ROUTING
PAGES = dict(zip(PAGE_NAMES, [page_overview, page_products, page_scorecard, page_categories, page_pareto,
                              page_matrix, page_stores, page_when, page_simulators, page_recommendations,
                              page_method]))
PAGES[choice]()
