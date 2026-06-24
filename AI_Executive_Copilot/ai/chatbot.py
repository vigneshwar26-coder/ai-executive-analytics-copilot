"""
ai/chatbot.py  –  AI-Powered Executive Chatbot
Converts natural language → SQL → DataFrame → Chart + Explanation
Works WITHOUT an OpenAI key (rule-based fallback) and WITH one (GPT-4).
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import re
import pandas as pd
from etl.load import query as run_sql, get_engine

# ─────────────────────────────────────────
# Schema context for the LLM
# ─────────────────────────────────────────
SCHEMA_CONTEXT = """
You are an AI assistant for ABC Retail Pvt Ltd.
The data warehouse has these tables in SQLite:

fact_sales     : OrderID, OrderDate, CustomerID, ProductID, StoreID, Region, City,
                 Category, SubCategory, Quantity, UnitPrice, Discount, Sales, Profit,
                 ShipMode, DateKey, ProfitMargin, Revenue, Year, Month, YearMonth, Quarter

dim_customer   : CustomerID, CustomerName, Email, Segment, Region, City, JoinDate,
                 Age, Gender, Tenure_days, AgeGroup

dim_product    : ProductID, ProductName, Category, SubCategory, Brand, CostPrice,
                 SalePrice, Weight_kg, ProfitMargin_pct, PriceRange

dim_store      : StoreID, StoreName, Region, City, Size_sqft, OpenDate,
                 StoreAge_yrs, SizeCategory

dim_date       : DateKey, FullDate, Year, Quarter, Month, MonthName, Week,
                 DayOfWeek, IsWeekend, IsHoliday, YearMonth

fact_inventory : ProductID, StoreID, StockQuantity, ReorderLevel, LastRestocked,
                 LowStock, StockStatus

Rules:
- Always write valid SQLite SQL.
- Use date() for date comparisons.
- Always add LIMIT 100 unless the question asks for all.
- Return ONLY the SQL query, nothing else.
"""

# ─────────────────────────────────────────
# Rule-based NL→SQL (works without API key)
# ─────────────────────────────────────────
RULES = [
    # Revenue / Sales
    (r'top (\d+) customer',
     lambda m: f"""SELECT c.CustomerName, ROUND(SUM(f.Sales),2) AS TotalSales,
     COUNT(DISTINCT f.OrderID) AS Orders
     FROM fact_sales f JOIN dim_customer c ON f.CustomerID=c.CustomerID
     GROUP BY c.CustomerName ORDER BY TotalSales DESC LIMIT {m.group(1)}"""),

    (r'top (\d+) product',
     lambda m: f"""SELECT d.ProductName, d.Category, ROUND(SUM(f.Sales),2) AS Revenue
     FROM fact_sales f JOIN dim_product d ON f.ProductID=d.ProductID
     GROUP BY d.ProductName, d.Category ORDER BY Revenue DESC LIMIT {m.group(1)}"""),

    (r'revenue by (region|city|category)',
     lambda m: f"""SELECT {m.group(1).capitalize() if m.group(1)!='category' else 'Category'},
     ROUND(SUM(Sales),2) AS Revenue, ROUND(SUM(Profit),2) AS Profit
     FROM fact_sales GROUP BY {m.group(1).capitalize() if m.group(1)!='category' else 'Category'}
     ORDER BY Revenue DESC"""),

    (r'monthly (revenue|sales)',
     lambda _: """SELECT YearMonth, ROUND(SUM(Sales),2) AS Revenue,
     ROUND(SUM(Profit),2) AS Profit, COUNT(DISTINCT OrderID) AS Orders
     FROM fact_sales GROUP BY YearMonth ORDER BY YearMonth"""),

    (r'(annual|yearly) (revenue|sales)',
     lambda _: """SELECT Year, ROUND(SUM(Sales),2) AS Revenue,
     ROUND(SUM(Profit),2) AS Profit
     FROM fact_sales GROUP BY Year ORDER BY Year"""),

    (r'low stock|out of stock|inventory alert',
     lambda _: """SELECT p.ProductName, p.Category, s.StoreName, i.StockQuantity,
     i.ReorderLevel, i.StockStatus
     FROM fact_inventory i
     JOIN dim_product p ON i.ProductID=p.ProductID
     JOIN dim_store s ON i.StoreID=s.StoreID
     WHERE i.LowStock=1 ORDER BY i.StockQuantity LIMIT 50"""),

    (r'churn|at.risk customer',
     lambda _: """SELECT c.CustomerName, c.Segment, c.Region,
     ROUND(SUM(f.Sales),2) AS TotalSpent,
     MAX(date(f.OrderDate)) AS LastPurchase,
     CAST(julianday('now') - julianday(MAX(f.OrderDate)) AS INT) AS DaysSinceLast
     FROM fact_sales f JOIN dim_customer c ON f.CustomerID=c.CustomerID
     GROUP BY c.CustomerName, c.Segment, c.Region
     HAVING DaysSinceLast > 90
     ORDER BY DaysSinceLast DESC LIMIT 20"""),

    (r'profit margin by category',
     lambda _: """SELECT Category, ROUND(AVG(ProfitMargin),2) AS AvgMargin,
     ROUND(SUM(Profit),2) AS TotalProfit
     FROM fact_sales GROUP BY Category ORDER BY AvgMargin DESC"""),

    (r'sales.*(\d{4})',
     lambda m: f"""SELECT YearMonth, ROUND(SUM(Sales),2) AS Revenue
     FROM fact_sales WHERE Year={m.group(1)}
     GROUP BY YearMonth ORDER BY YearMonth"""),

    (r'(best|top) (region|city)',
     lambda m: f"""SELECT {'Region' if 'region' in m.group(2) else 'City'},
     ROUND(SUM(Sales),2) AS Revenue, ROUND(SUM(Profit),2) AS Profit
     FROM fact_sales
     GROUP BY {'Region' if 'region' in m.group(2) else 'City'}
     ORDER BY Revenue DESC LIMIT 10"""),

    (r'discount impact|effect of discount',
     lambda _: """SELECT
     CASE WHEN Discount=0 THEN 'No Discount'
          WHEN Discount<=0.10 THEN 'Low (1-10%)'
          WHEN Discount<=0.20 THEN 'Mid (11-20%)'
          ELSE 'High (>20%)' END AS DiscountTier,
     COUNT(*) AS Orders,
     ROUND(AVG(Sales),2) AS AvgSale,
     ROUND(AVG(ProfitMargin),2) AS AvgMargin
     FROM fact_sales GROUP BY DiscountTier"""),

    (r'kpi|summary|overview',
     lambda _: """SELECT
     ROUND(SUM(Sales),0)         AS TotalRevenue,
     ROUND(SUM(Profit),0)        AS TotalProfit,
     ROUND(AVG(ProfitMargin),2)  AS AvgMargin,
     COUNT(DISTINCT OrderID)     AS TotalOrders,
     COUNT(DISTINCT CustomerID)  AS UniqueCustomers,
     COUNT(DISTINCT ProductID)   AS ProductsSold
     FROM fact_sales"""),
]

def nl_to_sql_rulebased(question: str) -> str | None:
    q = question.lower()
    for pattern, builder in RULES:
        m = re.search(pattern, q)
        if m:
            return builder(m).strip()
    return None

# ─────────────────────────────────────────
# OpenAI-powered NL→SQL (optional)
# ─────────────────────────────────────────
def nl_to_sql_openai(question: str) -> str | None:
    try:
        import openai
        api_key = os.getenv('OPENAI_API_KEY', '')
        if not api_key:
            return None
        client  = openai.OpenAI(api_key=api_key)
        resp    = client.chat.completions.create(
            model='gpt-3.5-turbo',
            messages=[
                {'role': 'system', 'content': SCHEMA_CONTEXT},
                {'role': 'user',   'content': f"Write SQL for: {question}"},
            ],
            temperature=0,
            max_tokens=400,
        )
        sql = resp.choices[0].message.content.strip()
        sql = re.sub(r'^```sql|^```|```$', '', sql, flags=re.M).strip()
        return sql
    except Exception as e:
        print(f"[OPENAI] Error: {e}")
        return None

# ─────────────────────────────────────────
# Generate insight text
# ─────────────────────────────────────────
def generate_insight(question: str, df: pd.DataFrame) -> str:
    if df.empty:
        return "No data found for your query."

    rows = len(df)
    cols = df.columns.tolist()

    # Try numeric summary
    num_cols = df.select_dtypes(include='number').columns.tolist()
    insight  = f"Found {rows} records. "

    if num_cols:
        top_col = num_cols[0]
        if rows == 1:
            val = df[top_col].iloc[0]
            insight += f"The value is ₹{val:,.0f}." if val > 1000 else f"The value is {val}."
        else:
            total = df[top_col].sum()
            top_r = df.iloc[0]
            insight += f"Total {top_col}: ₹{total:,.0f}. "
            if len(cols) >= 2:
                label_col = [c for c in cols if c not in num_cols]
                if label_col:
                    insight += f"Top: {top_r[label_col[0]]} with ₹{top_r[top_col]:,.0f}."

    # Recommendation hints
    q = question.lower()
    if 'churn' in q:
        insight += " 🚨 Consider targeted retention campaigns for these customers."
    if 'low stock' in q or 'inventory' in q:
        insight += " 📦 Reorder immediately to avoid stockout losses."
    if 'margin' in q:
        low = df[df[num_cols[0]] < 10] if num_cols else pd.DataFrame()
        if not low.empty:
            insight += f" ⚠️ {len(low)} items have margin below 10% — review pricing."

    return insight

# ─────────────────────────────────────────
# Main chat function
# ─────────────────────────────────────────
def ask(question: str) -> dict:
    """
    Returns:
      { sql, dataframe, insight, chart_type, error }
    """
    # 1. Generate SQL
    sql = nl_to_sql_openai(question) or nl_to_sql_rulebased(question)

    if not sql:
        return {
            'sql':       None,
            'dataframe': pd.DataFrame(),
            'insight':   "I couldn't understand that question. Try: 'Show top 10 customers' or 'Monthly revenue'.",
            'chart_type': None,
            'error':     'No SQL generated',
        }

    # 2. Execute
    try:
        df = run_sql(sql)
    except Exception as e:
        return {
            'sql':       sql,
            'dataframe': pd.DataFrame(),
            'insight':   f"SQL error: {e}",
            'chart_type': None,
            'error':     str(e),
        }

    # 3. Insight
    insight = generate_insight(question, df)

    # 4. Chart hint
    q = question.lower()
    chart = 'bar'
    if any(w in q for w in ['monthly','trend','time','year','annual']): chart = 'line'
    if any(w in q for w in ['share','percent','distribution','breakdown']): chart = 'pie'
    if any(w in q for w in ['scatter','correlation']): chart = 'scatter'

    return {
        'sql':        sql,
        'dataframe':  df,
        'insight':    insight,
        'chart_type': chart,
        'error':      None,
    }


if __name__ == '__main__':
    tests = [
        "Show top 10 customers",
        "Monthly revenue",
        "Revenue by region",
        "Show low stock items",
        "KPI summary",
    ]
    for q in tests:
        print(f"\n❓ {q}")
        res = ask(q)
        print(f"📊 SQL: {res['sql'][:80]}…")
        print(f"💡 {res['insight']}")
        print(res['dataframe'].head(3).to_string())
