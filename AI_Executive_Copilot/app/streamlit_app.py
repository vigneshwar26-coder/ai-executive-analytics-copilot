"""
app/streamlit_app.py  –  AI-Powered Executive Analytics Copilot
ABC Retail Pvt Ltd | Built for BloomfieldX Demo
Run:  streamlit run app/streamlit_app.py
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import warnings
warnings.filterwarnings('ignore')

from etl.load import query
from ai.chatbot import ask as ai_ask

# ─────────────────────────────────────────────────────────────────────────────
# Page config
# ─────────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="ABC Retail – Executive Copilot",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed",   # ← collapsed by default = more space
)

# ─────────────────────────────────────────────────────────────────────────────
# Premium CSS
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

  * { font-family: 'Inter', sans-serif !important; }

  [data-testid="stAppViewContainer"] {
    background: linear-gradient(135deg, #0a0e1a 0%, #0d1224 50%, #0a0e1a 100%);
    min-height: 100vh;
  }
  [data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0d1224 0%, #111827 100%);
    border-right: 1px solid rgba(99,102,241,0.2);
    width: 200px !important;            /* narrower sidebar */
  }
  /* Collapsed sidebar arrow button styling */
  [data-testid="collapsedControl"] { color: #6366f1 !important; }

  /* ── REMOVE BLACK TOP BAR ── */
  #MainMenu        { visibility: hidden; }
  header           { visibility: hidden; height: 0 !important; }
  footer           { visibility: hidden; }
  [data-testid="stHeader"]          { display: none !important; }
  [data-testid="stToolbar"]         { display: none !important; }
  [data-testid="stDecoration"]      { display: none !important; }
  [data-testid="stStatusWidget"]    { display: none !important; }
  .stDeployButton                   { display: none !important; }
  ._profileContainer_gzau3_53       { display: none !important; }

  /* Main content takes full remaining width */
  .block-container {
    padding: 0.5rem 1rem 0.5rem !important;
    max-width: 100% !important;
    margin-top: 0 !important;
  }

  /* Remove extra top gap completely */
  [data-testid="stAppViewBlockContainer"] { padding-top: 0 !important; }
  .main .block-container                  { padding-top: 0.2rem !important; }

  /* Tighten the gap Streamlit inserts between stacked elements */
  div[data-testid="stVerticalBlock"] > div { gap: 0.25rem !important; }
  [data-testid="element-container"]       { margin-bottom: 0 !important; }

  /* ── Sidebar brand ── */
  .brand-box {
    background: linear-gradient(135deg, #1e1b4b, #312e81);
    border: 1px solid rgba(99,102,241,0.4);
    border-radius: 14px;
    padding: 16px;
    text-align: center;
    margin-bottom: 20px;
  }
  .brand-title { font-size: 18px; font-weight: 700; color: #fff; letter-spacing: 0.5px; }
  .brand-sub   { font-size: 11px; color: #a5b4fc; margin-top: 3px; }

  /* ── Page header ── */
  .page-header {
    background: linear-gradient(90deg, rgba(99,102,241,0.15) 0%, rgba(139,92,246,0.08) 100%);
    border: 1px solid rgba(99,102,241,0.25);
    border-radius: 12px;
    padding: 9px 18px;
    margin-bottom: 8px;
    display: flex;
    align-items: center;
    gap: 12px;
  }
  .page-header-icon  { font-size: 22px; }
  .page-header-title { font-size: 18px; font-weight: 700; color: #e2e8f0; margin: 0; }
  .page-header-sub   { font-size: 11px; color: #94a3b8; margin: 1px 0 0; }

  /* ── KPI Cards ── */
  .kpi-card {
    background: linear-gradient(135deg, #13192b 0%, #1a2236 100%);
    border: 1px solid rgba(99,102,241,0.2);
    border-radius: 12px;
    padding: 11px 10px 9px;
    text-align: center;
    position: relative;
    overflow: hidden;
  }
  .kpi-card::before {
    content: '';
    position: absolute; top: 0; left: 0; right: 0;
    height: 3px;
    background: linear-gradient(90deg, #6366f1, #8b5cf6);
  }
  .kpi-icon  { font-size: 17px; margin-bottom: 2px; }
  .kpi-label { font-size: 9px; color: #64748b; letter-spacing: 0.8px; text-transform: uppercase; font-weight: 500; }
  .kpi-value { font-size: 19px; font-weight: 700; color: #f1f5f9; margin: 3px 0 2px; line-height: 1.1; }
  .kpi-pos   { color: #10b981; font-size: 10px; font-weight: 500; }
  .kpi-neg   { color: #f43f5e; font-size: 10px; font-weight: 500; }
  .kpi-neu   { color: #94a3b8; font-size: 10px; }

  /* ── Section headers ── */
  .sec-head {
    font-size: 12px; font-weight: 600; color: #c7d2fe;
    letter-spacing: 0.5px; text-transform: uppercase;
    margin: 4px 0 6px;
    display: flex; align-items: center; gap: 8px;
  }
  .sec-head::after {
    content: ''; flex: 1; height: 1px;
    background: linear-gradient(90deg, rgba(99,102,241,0.4), transparent);
  }

  /* ── Chart containers ── */
  .chart-box {
    background: #111827;
    border: 1px solid rgba(99,102,241,0.15);
    border-radius: 16px;
    padding: 20px;
    margin-bottom: 16px;
  }

  /* ── Insight banner ── */
  .insight-banner {
    background: linear-gradient(90deg, rgba(16,185,129,0.12), rgba(6,182,212,0.08));
    border: 1px solid rgba(16,185,129,0.3);
    border-left: 4px solid #10b981;
    border-radius: 10px;
    padding: 10px 16px;
    color: #d1fae5;
    font-size: 13px;
    margin: 10px 0 0;
  }

  /* ── Alert banner ── */
  .alert-banner {
    background: rgba(244,63,94,0.1);
    border: 1px solid rgba(244,63,94,0.3);
    border-left: 4px solid #f43f5e;
    border-radius: 10px;
    padding: 10px 16px;
    color: #fecdd3;
    font-size: 13px;
    margin: 10px 0;
  }

  /* ── Chat bubbles ── */
  .bubble-user {
    background: linear-gradient(135deg, #4f46e5, #7c3aed);
    color: white; border-radius: 18px 18px 4px 18px;
    padding: 12px 16px; margin: 10px 0 10px 20%;
    font-size: 14px; line-height: 1.5;
    box-shadow: 0 4px 15px rgba(99,102,241,0.3);
  }
  .bubble-ai {
    background: #1e293b;
    border: 1px solid rgba(99,102,241,0.2);
    color: #e2e8f0; border-radius: 18px 18px 18px 4px;
    padding: 12px 16px; margin: 10px 20% 10px 0;
    font-size: 14px; line-height: 1.5;
    border-left: 3px solid #6366f1;
  }

  /* ── Streamlit tweaks ── */
  [data-testid="stMetricValue"] { color: #f1f5f9 !important; font-size: 22px !important; font-weight: 700 !important; }
  [data-testid="stMetricLabel"] { color: #64748b !important; font-size: 11px !important; }
  .stTabs [data-baseweb="tab"] { color: #94a3b8 !important; font-size: 13px !important; }
  .stTabs [aria-selected="true"] { color: #a5b4fc !important; border-bottom-color: #6366f1 !important; }
  div[data-testid="stHorizontalBlock"] > div { padding: 0 4px; }
  div[data-testid="stHorizontalBlock"] { gap: 0.4rem !important; }
  .stDataFrame { border-radius: 12px; overflow: hidden; }
  [data-testid="stSidebarNav"] { display: none; }
  h1,h2,h3 { color: #e2e8f0 !important; }
  .stButton > button {
    background: linear-gradient(135deg, #4f46e5, #7c3aed) !important;
    color: white !important; border: none !important;
    border-radius: 8px !important; font-size: 12px !important;
    padding: 6px 14px !important;
  }
  .stDownloadButton > button {
    background: linear-gradient(135deg, #059669, #0d9488) !important;
    color: white !important; border: none !important;
    border-radius: 8px !important;
  }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# Sidebar
# ─────────────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div class="brand-box">
      <div style="font-size:32px">🏪</div>
      <div class="brand-title">ABC Retail</div>
      <div class="brand-sub">Executive Analytics Copilot</div>
    </div>
    """, unsafe_allow_html=True)

    page = st.radio("", [
        "🏠  Executive Dashboard",
        "📈  Sales Analytics",
        "👥  Customer Insights",
        "📦  Inventory Monitor",
        "🔮  Forecasting",
        "🤖  AI Chat Assistant",
        "📋  Reports",
    ], label_visibility="collapsed")

    st.markdown("---")
    st.markdown('<div style="font-size:11px;color:#64748b;text-transform:uppercase;letter-spacing:1px;margin-bottom:10px">FILTERS</div>', unsafe_allow_html=True)

    years = query("SELECT DISTINCT Year FROM fact_sales ORDER BY Year")['Year'].tolist()
    sel_years = st.multiselect("📅 Year", years, default=years)
    regions = query("SELECT DISTINCT Region FROM fact_sales ORDER BY Region")['Region'].tolist()
    sel_regions = st.multiselect("🌍 Region", regions, default=regions)

    st.markdown("---")
    st.markdown('<div style="font-size:10px;color:#475569;text-align:center">100 Stores · ₹500Cr ARR<br>Powered by AI + ML</div>', unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────────────────────
def yf():
    return f"Year IN ({','.join(map(str,sel_years))})" if sel_years else "1=1"

def rf():
    return f"Region IN ({','.join([repr(r) for r in sel_regions])})" if sel_regions else "1=1"

def bf():
    return f"{yf()} AND {rf()}"

CHART_THEME = dict(
    paper_bgcolor='rgba(0,0,0,0)',
    plot_bgcolor='rgba(0,0,0,0)',
    font_color='#94a3b8',
    font_size=11,
    margin=dict(l=6, r=6, t=24, b=6),
    legend=dict(bgcolor='rgba(30,41,59,0.8)', bordercolor='rgba(99,102,241,0.2)',
                borderwidth=1, font_size=10, orientation='h', y=1.12, x=0),
    xaxis=dict(gridcolor='rgba(99,102,241,0.08)', showgrid=True, zeroline=False),
    yaxis=dict(gridcolor='rgba(99,102,241,0.08)', showgrid=True, zeroline=False),
)

def apply_theme(fig, h=250):           # natural height without zoom hack
    fig.update_layout(**CHART_THEME, height=h)
    return fig

def page_header(icon, title, subtitle):
    st.markdown(f"""
    <div class="page-header">
      <div class="page-header-icon">{icon}</div>
      <div>
        <div class="page-header-title">{title}</div>
        <div class="page-header-sub">{subtitle}</div>
      </div>
    </div>""", unsafe_allow_html=True)

def section(label):
    st.markdown(f'<div class="sec-head">{label}</div>', unsafe_allow_html=True)

def kpi_card(col, icon, label, value, delta=None, prefix="₹", suffix="", delta_label="YoY"):
    with col:
        delta_html = ""
        if delta is not None:
            cls   = "kpi-pos" if delta >= 0 else "kpi-neg"
            arrow = "▲" if delta >= 0 else "▼"
            delta_html = f'<div class="{cls}">{arrow} {abs(delta):.1f}% {delta_label}</div>'
        else:
            delta_html = '<div class="kpi-neu">— &nbsp;</div>'
        col.markdown(f"""
        <div class="kpi-card">
          <div class="kpi-icon">{icon}</div>
          <div class="kpi-label">{label}</div>
          <div class="kpi-value">{prefix}{value:,.0f}{suffix}</div>
          {delta_html}
        </div>""", unsafe_allow_html=True)


# ═════════════════════════════════════════════════════════════════════════════
# ① EXECUTIVE DASHBOARD
# ═════════════════════════════════════════════════════════════════════════════
if "Executive Dashboard" in page:
    page_header("🏠", "Executive Dashboard", "Real-time KPIs · Revenue trends · Regional breakdown · Top products")

    kpi = query(f"""
        SELECT ROUND(SUM(Sales),0)  AS Revenue,
               ROUND(SUM(Profit),0) AS Profit,
               ROUND(AVG(ProfitMargin),2) AS AvgMargin,
               COUNT(DISTINCT OrderID)    AS Orders,
               COUNT(DISTINCT CustomerID) AS Customers,
               ROUND(SUM(Sales)/COUNT(DISTINCT OrderID),2) AS AOV
        FROM fact_sales WHERE {bf()}
    """).iloc[0]

    prev_year = (min(sel_years) - 1) if sel_years else 2022
    prev = query(f"""
        SELECT ROUND(SUM(Sales),0) AS Revenue, ROUND(SUM(Profit),0) AS Profit
        FROM fact_sales WHERE Year={prev_year} AND {rf()}
    """).iloc[0]

    prev_rev  = prev['Revenue']  if prev['Revenue']  is not None else 0
    prev_pro  = prev['Profit']   if prev['Profit']   is not None else 0
    curr_rev  = kpi['Revenue']   if kpi['Revenue']   is not None else 0
    curr_pro  = kpi['Profit']    if kpi['Profit']    is not None else 0
    rev_delta = ((curr_rev - prev_rev) / max(prev_rev, 1) * 100) if prev_rev > 0 else 0.0
    pro_delta = ((curr_pro - prev_pro) / max(prev_pro, 1) * 100) if prev_pro > 0 else 0.0

    c1,c2,c3,c4,c5,c6 = st.columns(6)
    kpi_card(c1, "💰", "Total Revenue",    kpi['Revenue'],  rev_delta)
    kpi_card(c2, "📈", "Total Profit",     kpi['Profit'],   pro_delta)
    kpi_card(c3, "🎯", "Profit Margin",    kpi['AvgMargin'],None,  prefix="", suffix="%")
    kpi_card(c4, "🛒", "Total Orders",     kpi['Orders'],   None,  prefix="")
    kpi_card(c5, "👥", "Unique Customers", kpi['Customers'],None,  prefix="")
    kpi_card(c6, "🧾", "Avg Order Value",  kpi['AOV'],      None)

    # Row 1
    col1, col2 = st.columns([2.2, 1])
    with col1:
        section("📊 Monthly Revenue & Profit Trend")
        monthly = query(f"""
            SELECT YearMonth,
                   ROUND(SUM(Sales),0)  AS Revenue,
                   ROUND(SUM(Profit),0) AS Profit
            FROM fact_sales WHERE {bf()}
            GROUP BY YearMonth ORDER BY YearMonth
        """)
        fig = make_subplots(specs=[[{"secondary_y": True}]])
        fig.add_trace(go.Bar(x=monthly['YearMonth'], y=monthly['Revenue'],
                             name='Revenue', marker_color='#6366f1', opacity=0.85,
                             marker_line_width=0))
        fig.add_trace(go.Scatter(x=monthly['YearMonth'], y=monthly['Profit'],
                                 name='Profit', line=dict(color='#10b981', width=2),
                                 mode='lines+markers', marker=dict(size=3)),
                      secondary_y=True)
        apply_theme(fig, 250)
        fig.update_layout(title=dict(text='', font_size=13))
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        section("🍩 Revenue by Category")
        cat_df = query(f"""
            SELECT Category, ROUND(SUM(Sales),0) AS Revenue
            FROM fact_sales WHERE {bf()}
            GROUP BY Category ORDER BY Revenue DESC
        """)
        fig2 = px.pie(cat_df, values='Revenue', names='Category',
                      color_discrete_sequence=['#6366f1','#8b5cf6','#a78bfa',
                                               '#06b6d4','#10b981','#f59e0b','#f43f5e'],
                      hole=0.55)
        fig2.update_traces(textposition='outside', textfont_size=9,
                           marker=dict(line=dict(color='#0a0e1a', width=2)))
        apply_theme(fig2, 250)
        st.plotly_chart(fig2, use_container_width=True)

    # Row 2
    col3, col4 = st.columns(2)
    with col3:
        section("🌍 Revenue vs Profit by Region")
        reg_df = query(f"""
            SELECT Region, ROUND(SUM(Sales),0) AS Revenue, ROUND(SUM(Profit),0) AS Profit
            FROM fact_sales WHERE {bf()} GROUP BY Region ORDER BY Revenue DESC
        """)
        fig3 = px.bar(reg_df, x='Region', y=['Revenue','Profit'], barmode='group',
                      color_discrete_map={'Revenue':'#6366f1','Profit':'#10b981'})
        fig3.update_traces(marker_line_width=0)
        apply_theme(fig3, 220)
        st.plotly_chart(fig3, use_container_width=True)

    with col4:
        section("🏆 Top 10 Products by Revenue")
        top_p = query(f"""
            SELECT d.ProductName, ROUND(SUM(f.Sales),0) AS Revenue
            FROM fact_sales f JOIN dim_product d ON f.ProductID=d.ProductID
            WHERE f.Year IN ({','.join(map(str,sel_years)) if sel_years else '2022,2023,2024'})
              AND f.Region IN ({','.join([repr(r) for r in sel_regions]) if sel_regions else "'North','South','East','West','Central'"})
            GROUP BY d.ProductName ORDER BY Revenue DESC LIMIT 10
        """)
        fig4 = px.bar(top_p, x='Revenue', y='ProductName', orientation='h',
                      color='Revenue', color_continuous_scale='Purples')
        fig4.update_traces(marker_line_width=0)
        fig4.update_layout(yaxis={'categoryorder':'total ascending'}, coloraxis_showscale=False)
        apply_theme(fig4, 220)
        st.plotly_chart(fig4, use_container_width=True)

    # Insight
    top_region = query(f"SELECT Region, ROUND(SUM(Sales),0) AS R FROM fact_sales WHERE {bf()} GROUP BY Region ORDER BY R DESC LIMIT 1").iloc[0]
    st.markdown(f"""
    <div class="insight-banner">
      💡 <b>AI Insight:</b> <b>{top_region['Region']}</b> is the highest-performing region with
      ₹{top_region['R']:,.0f} in revenue. Consider replicating its strategies in lower-performing regions.
    </div>""", unsafe_allow_html=True)

    # Row 3 — fills blank space below
    st.markdown("<div style='margin-top:10px'></div>", unsafe_allow_html=True)
    col5, col6, col7 = st.columns([1.1, 1.1, 0.8])

    with col5:
        section("📅 Monthly Revenue Heatmap")
        heat_df = query(f"""
            SELECT strftime('%Y', OrderDate) AS Year,
                   CAST(strftime('%m', OrderDate) AS INTEGER) AS Month,
                   ROUND(SUM(Sales)/1e6, 2) AS RevM
            FROM fact_sales WHERE {bf()}
            GROUP BY Year, Month ORDER BY Year, Month
        """)
        if not heat_df.empty:
            import calendar
            heat_df['MonthName'] = heat_df['Month'].apply(lambda m: calendar.month_abbr[m])
            pivot = heat_df.pivot(index='Year', columns='MonthName', values='RevM')
            month_order = [calendar.month_abbr[i] for i in range(1, 13)]
            pivot = pivot.reindex(columns=[m for m in month_order if m in pivot.columns])
            fig_h = go.Figure(data=go.Heatmap(
                z=pivot.values,
                x=pivot.columns.tolist(),
                y=pivot.index.tolist(),
                colorscale='Purples',
                text=pivot.values,
                texttemplate='%{text:.1f}M',
                textfont=dict(size=9),
                hoverongaps=False,
                colorbar=dict(thickness=8, len=0.8, tickfont=dict(size=9))
            ))
            apply_theme(fig_h, 180)
            fig_h.update_layout(
                xaxis=dict(side='bottom', tickfont=dict(size=9)),
                yaxis=dict(tickfont=dict(size=9)),
                margin=dict(l=4, r=4, t=6, b=4)
            )
            st.plotly_chart(fig_h, use_container_width=True)

    with col6:
        section("📊 Year-over-Year Revenue by Category")
        yoy_df = query(f"""
            SELECT Year, Category, ROUND(SUM(Sales),0) AS Revenue
            FROM fact_sales WHERE {bf()}
            GROUP BY Year, Category ORDER BY Year, Revenue DESC
        """)
        if not yoy_df.empty:
            fig_yoy = px.bar(
                yoy_df, x='Category', y='Revenue', color='Year',
                barmode='group',
                color_discrete_sequence=['#6366f1','#10b981','#f59e0b','#f43f5e']
            )
            fig_yoy.update_traces(marker_line_width=0)
            apply_theme(fig_yoy, 180)
            fig_yoy.update_layout(
                xaxis_tickangle=-25,
                xaxis=dict(tickfont=dict(size=8)),
                legend=dict(orientation='h', y=1.18, x=0, font_size=9)
            )
            st.plotly_chart(fig_yoy, use_container_width=True)

    with col7:
        section("🏙️ Top 5 Cities by Revenue")
        city_top = query(f"""
            SELECT City, Region, ROUND(SUM(Sales),0) AS Revenue
            FROM fact_sales WHERE {bf()}
            GROUP BY City, Region ORDER BY Revenue DESC LIMIT 5
        """)
        if not city_top.empty:
            fig_city = px.bar(
                city_top, x='Revenue', y='City', orientation='h',
                color='Region',
                color_discrete_sequence=['#6366f1','#10b981','#f59e0b','#f43f5e','#06b6d4']
            )
            fig_city.update_traces(marker_line_width=0)
            fig_city.update_layout(yaxis={'categoryorder': 'total ascending'}, coloraxis_showscale=False)
            apply_theme(fig_city, 180)
            fig_city.update_layout(
                legend=dict(orientation='h', y=1.18, x=0, font_size=9),
                yaxis=dict(tickfont=dict(size=9)),
                xaxis=dict(tickfont=dict(size=8))
            )
            st.plotly_chart(fig_city, use_container_width=True)


# ═════════════════════════════════════════════════════════════════════════════
# ② SALES ANALYTICS
# ═════════════════════════════════════════════════════════════════════════════
elif "Sales Analytics" in page:
    page_header("📈", "Sales Analytics", "Regional breakdown · Category performance · Discount impact")

    tab1, tab2, tab3 = st.tabs(["🗺️  Region & City", "📦  Category Deep-Dive", "🏷️  Discount Analysis"])

    with tab1:
        city_df = query(f"""
            SELECT Region, City, ROUND(SUM(Sales),0) AS Revenue,
                   ROUND(SUM(Profit),0) AS Profit, ROUND(AVG(ProfitMargin),2) AS Margin
            FROM fact_sales WHERE {bf()} GROUP BY Region, City ORDER BY Revenue DESC
        """)
        fig = px.treemap(city_df, path=['Region','City'], values='Revenue',
                         color='Margin', color_continuous_scale='RdYlGn',
                         color_continuous_midpoint=15)
        fig.update_traces(textfont_size=12)
        apply_theme(fig, 360)
        fig.update_layout(title=dict(text='Revenue by Region → City  (colour = Profit Margin %)', font_color='#c7d2fe'))
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(city_df, use_container_width=True, height=220)

    with tab2:
        sub_df = query(f"""
            SELECT Category, SubCategory,
                   ROUND(SUM(Sales),0) AS Revenue, ROUND(SUM(Profit),0) AS Profit
            FROM fact_sales WHERE {bf()} GROUP BY Category, SubCategory ORDER BY Revenue DESC
        """)
        col1, col2 = st.columns(2)
        with col1:
            fig2 = px.sunburst(sub_df, path=['Category','SubCategory'], values='Revenue',
                               color='Profit', color_continuous_scale='Purples',
                               title='Revenue by Category → Sub-Category')
            apply_theme(fig2, 320)
            st.plotly_chart(fig2, use_container_width=True)
        with col2:
            top_sub = sub_df.groupby('Category')[['Revenue','Profit']].sum().reset_index().sort_values('Revenue', ascending=True)
            fig3 = px.bar(top_sub, x='Revenue', y='Category', orientation='h',
                          color='Profit', color_continuous_scale='Purples',
                          title='Revenue & Profit by Category')
            fig3.update_layout(coloraxis_showscale=False)
            apply_theme(fig3, 320)
            st.plotly_chart(fig3, use_container_width=True)

    with tab3:
        disc_df = query(f"""
            SELECT
              CASE WHEN Discount=0     THEN '🚫 No Discount'
                   WHEN Discount<=0.10 THEN '🟢 Low (1-10%)'
                   WHEN Discount<=0.20 THEN '🟡 Mid (11-20%)'
                   ELSE '🔴 High (>20%)' END AS DiscountTier,
              COUNT(*) AS Orders,
              ROUND(AVG(Sales),2)        AS AvgSale,
              ROUND(AVG(ProfitMargin),2) AS AvgMargin
            FROM fact_sales WHERE {bf()} GROUP BY DiscountTier
        """)
        col1, col2, col3 = st.columns(3)
        with col1:
            fig4 = px.bar(disc_df, x='DiscountTier', y='AvgSale',
                          title='Avg Sale per Order', color='AvgSale',
                          color_continuous_scale='Blues')
            fig4.update_layout(coloraxis_showscale=False, xaxis_tickangle=-20)
            apply_theme(fig4, 240)
            st.plotly_chart(fig4, use_container_width=True)
        with col2:
            fig5 = px.bar(disc_df, x='DiscountTier', y='AvgMargin',
                          title='Avg Profit Margin %', color='AvgMargin',
                          color_continuous_scale='RdYlGn')
            fig5.update_layout(coloraxis_showscale=False, xaxis_tickangle=-20)
            apply_theme(fig5, 240)
            st.plotly_chart(fig5, use_container_width=True)
        with col3:
            fig6 = px.bar(disc_df, x='DiscountTier', y='Orders',
                          title='Order Count', color='Orders',
                          color_continuous_scale='Purples')
            fig6.update_layout(coloraxis_showscale=False, xaxis_tickangle=-20)
            apply_theme(fig6, 240)
            st.plotly_chart(fig6, use_container_width=True)
        st.dataframe(disc_df, use_container_width=True)


# ═════════════════════════════════════════════════════════════════════════════
# ③ CUSTOMER INSIGHTS
# ═════════════════════════════════════════════════════════════════════════════
elif "Customer Insights" in page:
    page_header("👥", "Customer Insights", "Top customers · RFM segmentation · At-risk detection")

    tab1, tab2, tab3 = st.tabs(["🏅  Top Customers", "🔢  RFM Segmentation", "⚠️  At-Risk Customers"])

    with tab1:
        top_c = query(f"""
            SELECT c.CustomerName, c.Segment, c.Region,
                   ROUND(SUM(f.Sales),0)      AS TotalSpend,
                   COUNT(DISTINCT f.OrderID)  AS Orders,
                   ROUND(AVG(f.Sales),0)      AS AOV
            FROM fact_sales f JOIN dim_customer c ON f.CustomerID=c.CustomerID
            WHERE f.Year IN ({','.join(map(str,sel_years)) if sel_years else '2022,2023,2024'})
            GROUP BY c.CustomerName, c.Segment, c.Region
            ORDER BY TotalSpend DESC LIMIT 20
        """)
        fig = px.bar(top_c.head(15), x='TotalSpend', y='CustomerName', orientation='h',
                     color='Segment', title='Top 15 Customers by Lifetime Revenue',
                     color_discrete_sequence=['#6366f1','#10b981','#f59e0b'])
        fig.update_layout(yaxis={'categoryorder':'total ascending'})
        apply_theme(fig, 320)
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(top_c, use_container_width=True)

    with tab2:
        from ml.churn import rfm_segments
        with st.spinner("Running RFM analysis …"):
            rfm = rfm_segments()
        seg_counts = rfm['Segment'].value_counts().reset_index()
        seg_counts.columns = ['Segment','Count']

        col1, col2 = st.columns(2)
        with col1:
            fig2 = px.pie(seg_counts, values='Count', names='Segment',
                          title='Customer Segment Distribution', hole=0.5,
                          color_discrete_sequence=['#6366f1','#10b981','#f59e0b',
                                                   '#f43f5e','#06b6d4','#8b5cf6'])
            fig2.update_traces(marker=dict(line=dict(color='#0a0e1a', width=2)))
            apply_theme(fig2, 240)
            st.plotly_chart(fig2, use_container_width=True)
        with col2:
            fig3 = px.scatter(rfm, x='Recency', y='Monetary', size='Frequency',
                              color='Segment', title='RFM Scatter — Recency vs Monetary Value',
                              color_discrete_sequence=['#6366f1','#10b981','#f59e0b',
                                                       '#f43f5e','#06b6d4','#8b5cf6'],
                              size_max=18, opacity=0.8)
            apply_theme(fig3, 240)
            st.plotly_chart(fig3, use_container_width=True)

        champions = len(rfm[rfm['Segment']=='Champions'])
        at_risk   = len(rfm[rfm['Segment']=='At Risk'])
        st.markdown(f"""
        <div class="insight-banner">
          💡 You have <b>{champions}</b> Champion customers driving top revenue.
          <b>{at_risk}</b> customers are At Risk — send them a personalised offer within 7 days.
        </div>""", unsafe_allow_html=True)
        st.dataframe(rfm[['CustomerID','Recency','Frequency','Monetary','Segment']].head(50),
                     use_container_width=True)

    with tab3:
        at_risk_df = query("""
            SELECT c.CustomerName, c.Segment, c.Region,
                   ROUND(SUM(f.Sales),0) AS TotalSpent,
                   MAX(date(f.OrderDate)) AS LastPurchase,
                   CAST(julianday('now') - julianday(MAX(f.OrderDate)) AS INT) AS DaysSinceLast
            FROM fact_sales f JOIN dim_customer c ON f.CustomerID=c.CustomerID
            GROUP BY c.CustomerName, c.Segment, c.Region
            HAVING DaysSinceLast > 60 ORDER BY DaysSinceLast DESC LIMIT 30
        """)
        st.markdown(f"""
        <div class="alert-banner">
          🚨 <b>{len(at_risk_df)} customers</b> haven't purchased in 60+ days.
          Recommended action: launch a targeted re-engagement campaign with a 10% loyalty coupon.
        </div>""", unsafe_allow_html=True)
        st.dataframe(at_risk_df, use_container_width=True)


# ═════════════════════════════════════════════════════════════════════════════
# ④ INVENTORY MONITOR
# ═════════════════════════════════════════════════════════════════════════════
elif "Inventory" in page:
    page_header("📦", "Inventory Monitor", "Stock levels · Low-stock alerts · Reorder recommendations")

    inv_kpi = query("""
        SELECT COUNT(*) AS Total,
               SUM(CASE WHEN StockStatus='Out of Stock' THEN 1 ELSE 0 END) AS OOS,
               SUM(CASE WHEN StockStatus='Low Stock'    THEN 1 ELSE 0 END) AS Low,
               SUM(CASE WHEN StockStatus='In Stock'     THEN 1 ELSE 0 END) AS Good
        FROM fact_inventory
    """).iloc[0]

    c1,c2,c3,c4 = st.columns(4)
    kpi_card(c1,"📦","Total SKUs",      inv_kpi['Total'], None, prefix="")
    kpi_card(c2,"✅","In Stock",        inv_kpi['Good'],  None, prefix="")
    kpi_card(c3,"⚠️","Low Stock",      inv_kpi['Low'],   None, prefix="")
    kpi_card(c4,"🚫","Out of Stock",   inv_kpi['OOS'],   None, prefix="")

    st.markdown("<br>", unsafe_allow_html=True)
    col1, col2 = st.columns(2)
    with col1:
        cat_inv = query("""
            SELECT p.Category,
                   SUM(CASE WHEN i.StockStatus='Out of Stock' THEN 1 ELSE 0 END) AS OOS,
                   SUM(CASE WHEN i.StockStatus='Low Stock'    THEN 1 ELSE 0 END) AS Low
            FROM fact_inventory i JOIN dim_product p ON i.ProductID=p.ProductID
            GROUP BY p.Category ORDER BY OOS DESC
        """)
        fig = px.bar(cat_inv, x='Category', y=['OOS','Low'],
                     title='Stock Issues by Category', barmode='stack',
                     color_discrete_map={'OOS':'#f43f5e','Low':'#f59e0b'})
        fig.update_traces(marker_line_width=0)
        apply_theme(fig, 300)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        status_pie = query("""
            SELECT StockStatus, COUNT(*) AS Count FROM fact_inventory GROUP BY StockStatus
        """)
        fig2 = px.pie(status_pie, values='Count', names='StockStatus',
                      title='Overall Stock Status Distribution',
                      color_discrete_map={'In Stock':'#10b981','Low Stock':'#f59e0b','Out of Stock':'#f43f5e'},
                      hole=0.5)
        fig2.update_traces(marker=dict(line=dict(color='#0a0e1a', width=2)))
        apply_theme(fig2, 240)
        st.plotly_chart(fig2, use_container_width=True)

    section("🚨 Reorder Alert — Items Needing Immediate Action")
    alerts = query("""
        SELECT p.ProductName, p.Category, s.StoreName, s.Region,
               i.StockQuantity, i.ReorderLevel, i.StockStatus
        FROM fact_inventory i
        JOIN dim_product p ON i.ProductID=p.ProductID
        JOIN dim_store   s ON i.StoreID=s.StoreID
        WHERE i.LowStock=1 ORDER BY i.StockQuantity ASC LIMIT 100
    """)
    st.dataframe(alerts, use_container_width=True, height=320)


# ═════════════════════════════════════════════════════════════════════════════
# ⑤ FORECASTING
# ═════════════════════════════════════════════════════════════════════════════
elif "Forecasting" in page:
    page_header("🔮", "Sales Forecasting", "Prophet daily forecast · XGBoost monthly · Anomaly detection")

    tab1, tab2, tab3 = st.tabs(["📅  Daily Forecast (Prophet)", "📊  Monthly by Category (XGBoost)", "🔍  Anomaly Detection"])

    with tab1:
        periods = st.slider("Forecast horizon (days)", 30, 180, 90, step=15)
        with st.spinner("Running Prophet model …"):
            from ml.forecast import prophet_forecast
            daily = prophet_forecast(periods)
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=daily['Date'], y=daily['Upper'],
                                 fill=None, line=dict(color='rgba(99,102,241,0)'), name='', showlegend=False))
        fig.add_trace(go.Scatter(x=daily['Date'], y=daily['Lower'],
                                 fill='tonexty', fillcolor='rgba(99,102,241,0.12)',
                                 line=dict(color='rgba(99,102,241,0)'), name='Confidence Band'))
        fig.add_trace(go.Scatter(x=daily['Date'], y=daily['Forecast'],
                                 line=dict(color='#6366f1', width=2.5),
                                 name='Forecast', mode='lines'))
        apply_theme(fig, 320)
        fig.update_layout(title=dict(text=f'Daily Sales Forecast — Next {periods} Days', font_color='#c7d2fe', font_size=14))
        st.plotly_chart(fig, use_container_width=True)
        total_forecast = daily['Forecast'].sum()
        st.markdown(f"""
        <div class="insight-banner">
          📈 <b>Forecast Summary:</b> Predicted total revenue for next {periods} days is
          <b>₹{total_forecast:,.0f}</b>. Plan inventory and staffing accordingly.
        </div>""", unsafe_allow_html=True)

    with tab2:
        with st.spinner("Running XGBoost model …"):
            from ml.forecast import xgb_monthly_forecast
            monthly = xgb_monthly_forecast(3)
        fig2 = px.bar(monthly, x='Month', y='ForecastSales', color='Category',
                      title='3-Month Revenue Forecast by Category', barmode='group',
                      color_discrete_sequence=['#6366f1','#8b5cf6','#a78bfa',
                                               '#06b6d4','#10b981','#f59e0b','#f43f5e'])
        fig2.update_traces(marker_line_width=0)
        apply_theme(fig2, 240)
        st.plotly_chart(fig2, use_container_width=True)
        st.dataframe(monthly, use_container_width=True)

    with tab3:
        with st.spinner("Running Isolation Forest …"):
            from ml.churn import detect_anomalies
            anom_df = detect_anomalies()
        fig3 = px.scatter(anom_df, x='Day', y='DailySales',
                          color='IsAnomaly',
                          color_discrete_map={True:'#f43f5e', False:'#6366f1'},
                          title='Daily Sales — Anomaly Detection (Red = Anomaly)',
                          opacity=0.7)
        apply_theme(fig3, 240)
        st.plotly_chart(fig3, use_container_width=True)
        n_anom = anom_df['IsAnomaly'].sum()
        st.markdown(f"""
        <div class="alert-banner">
          🔍 <b>{n_anom} anomaly days</b> detected out of {len(anom_df)} total days.
          Investigate these dates for data issues, flash sales, or system errors.
        </div>""", unsafe_allow_html=True)
        st.dataframe(anom_df[anom_df['IsAnomaly']], use_container_width=True)


# ═════════════════════════════════════════════════════════════════════════════
# ⑥ AI CHAT ASSISTANT
# ═════════════════════════════════════════════════════════════════════════════
elif "AI Chat" in page:
    page_header("🤖", "AI Chat Assistant", "Ask any business question in plain English — AI generates SQL & insights instantly")

    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []

    # Suggested questions
    section("💡 Quick Questions — Click to Ask")
    suggestions = [
        "Show top 10 customers",
        "Monthly revenue trend",
        "Revenue by region",
        "Low stock items",
        "Profit margin by category",
        "KPI summary",
        "At risk customers",
        "Discount impact on sales",
    ]
    cols = st.columns(4)
    for i, s in enumerate(suggestions):
        if cols[i % 4].button(s, key=f"s{i}"):
            st.session_state['prefill'] = s

    st.markdown("---")
    prefill    = st.session_state.pop('prefill', '')
    user_input = st.chat_input("Type your question here … e.g. 'Show top 5 regions by profit'")
    if prefill and not user_input:
        user_input = prefill

    if user_input:
        with st.spinner("🤖 Generating SQL & insights …"):
            result = ai_ask(user_input)
        st.session_state.chat_history.append({'q': user_input, 'res': result})

    for turn in reversed(st.session_state.chat_history):
        st.markdown(f'<div class="bubble-user">💬 {turn["q"]}</div>', unsafe_allow_html=True)
        res = turn['res']
        if res['error']:
            st.markdown(f'<div class="bubble-ai">❌ {res["insight"]}</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="bubble-ai">💡 {res["insight"]}</div>', unsafe_allow_html=True)
            if res['sql']:
                with st.expander("🔍 View Generated SQL Query"):
                    st.code(res['sql'], language='sql')
            if not res['dataframe'].empty:
                df       = res['dataframe']
                num_cols = df.select_dtypes(include='number').columns.tolist()
                str_cols = df.select_dtypes(include='object').columns.tolist()
                if num_cols and str_cols and len(df) > 1:
                    ctype = res.get('chart_type', 'bar')
                    if ctype == 'line':
                        fig = px.line(df, x=df.columns[0], y=num_cols[0],
                                      color_discrete_sequence=['#6366f1'])
                    elif ctype == 'pie':
                        fig = px.pie(df, values=num_cols[0], names=str_cols[0], hole=0.45,
                                     color_discrete_sequence=['#6366f1','#8b5cf6','#10b981',
                                                              '#f59e0b','#f43f5e','#06b6d4'])
                    else:
                        fig = px.bar(df.head(20), x=str_cols[0], y=num_cols[0],
                                     color=num_cols[0], color_continuous_scale='Purples')
                        fig.update_layout(coloraxis_showscale=False)
                    apply_theme(fig, 300)
                    st.plotly_chart(fig, use_container_width=True)
                st.dataframe(df, use_container_width=True, height=200)


# ═════════════════════════════════════════════════════════════════════════════
# ⑦ REPORTS
# ═════════════════════════════════════════════════════════════════════════════
elif "Reports" in page:
    page_header("📋", "Automated Reports", "Download executive-ready Excel reports in one click")

    tab1, tab2, tab3 = st.tabs(["📊  Annual Summary", "🌍  Regional Report", "🛍️  Product Report"])

    def to_excel(df_dict):
        import io
        buf = io.BytesIO()
        with pd.ExcelWriter(buf, engine='openpyxl') as w:
            for sheet, df in df_dict.items():
                df.to_excel(w, sheet_name=sheet, index=False)
        return buf.getvalue()

    with tab1:
        ann = query(f"""
            SELECT Year,
                   ROUND(SUM(Sales),0)  AS Revenue,
                   ROUND(SUM(Profit),0) AS Profit,
                   ROUND(AVG(ProfitMargin),2) AS AvgMargin,
                   COUNT(DISTINCT OrderID)    AS Orders,
                   COUNT(DISTINCT CustomerID) AS Customers
            FROM fact_sales WHERE {bf()} GROUP BY Year ORDER BY Year
        """)
        st.dataframe(ann, use_container_width=True)
        fig = px.bar(ann, x='Year', y=['Revenue','Profit'], barmode='group',
                     color_discrete_map={'Revenue':'#6366f1','Profit':'#10b981'})
        fig.update_traces(marker_line_width=0)
        apply_theme(fig, 220)
        st.plotly_chart(fig, use_container_width=True)
        st.download_button("⬇️ Download Annual Summary (Excel)", data=to_excel({'Annual KPIs': ann}),
                           file_name="annual_summary.xlsx",
                           mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

    with tab2:
        reg = query(f"""
            SELECT Region, City, Year,
                   ROUND(SUM(Sales),0)  AS Revenue,
                   ROUND(SUM(Profit),0) AS Profit,
                   COUNT(DISTINCT OrderID) AS Orders
            FROM fact_sales WHERE {bf()} GROUP BY Region, City, Year ORDER BY Region, Revenue DESC
        """)
        st.dataframe(reg, use_container_width=True, height=320)
        st.download_button("⬇️ Download Regional Report (Excel)", data=to_excel({'Regional': reg}),
                           file_name="regional_report.xlsx",
                           mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

    with tab3:
        prod = query(f"""
            SELECT d.Category, d.ProductName,
                   ROUND(SUM(f.Sales),0)        AS Revenue,
                   ROUND(SUM(f.Profit),0)       AS Profit,
                   ROUND(AVG(f.ProfitMargin),2) AS Margin,
                   SUM(f.Quantity)              AS UnitsSold
            FROM fact_sales f JOIN dim_product d ON f.ProductID=d.ProductID
            WHERE f.Year IN ({','.join(map(str,sel_years)) if sel_years else '2022,2023,2024'})
            GROUP BY d.Category, d.ProductName ORDER BY Revenue DESC LIMIT 100
        """)
        st.dataframe(prod, use_container_width=True, height=320)
        st.download_button("⬇️ Download Product Report (Excel)", data=to_excel({'Products': prod}),
                           file_name="product_report.xlsx",
                           mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")