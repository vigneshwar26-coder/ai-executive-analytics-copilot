"""
ml/forecast.py  –  Sales Forecasting
Models: Prophet (time-series) + XGBoost (feature-based)
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')

from etl.load import query

# ─────────────────────────────────────────
# Prophet Forecast
# ─────────────────────────────────────────
def prophet_forecast(periods: int = 90) -> pd.DataFrame:
    """Forecast daily sales for next `periods` days using Prophet."""
    try:
        from prophet import Prophet
    except ImportError:
        print("[FORECAST] Prophet not installed; falling back to trend-based forecast.")
        return _fallback_forecast(periods)

    df = query("""
        SELECT date(OrderDate) AS ds, SUM(Sales) AS y
        FROM fact_sales
        GROUP BY date(OrderDate)
        ORDER BY ds
    """)
    df['ds'] = pd.to_datetime(df['ds'])

    model = Prophet(
        yearly_seasonality=True,
        weekly_seasonality=True,
        daily_seasonality=False,
        seasonality_mode='multiplicative',
        changepoint_prior_scale=0.1,
    )
    model.add_country_holidays(country_name='IN')
    model.fit(df)

    future = model.make_future_dataframe(periods=periods)
    forecast = model.predict(future)
    forecast = forecast[['ds','yhat','yhat_lower','yhat_upper']].tail(periods)
    forecast.columns = ['Date','Forecast','Lower','Upper']
    return forecast

def _fallback_forecast(periods: int = 90) -> pd.DataFrame:
    """Simple linear trend + seasonality when Prophet is unavailable."""
    df = query("""
        SELECT date(OrderDate) AS ds, SUM(Sales) AS y
        FROM fact_sales GROUP BY date(OrderDate) ORDER BY ds
    """)
    df['ds'] = pd.to_datetime(df['ds'])
    avg   = df['y'].mean()
    trend = (df['y'].iloc[-30:].mean() - df['y'].iloc[:30].mean()) / len(df)
    last  = df['ds'].max()
    dates = pd.date_range(last + pd.Timedelta('1D'), periods=periods)
    yhat  = [avg + trend * i + avg * 0.1 * np.sin(2 * np.pi * i / 7)
             for i in range(1, periods + 1)]
    return pd.DataFrame({'Date': dates,
                         'Forecast': yhat,
                         'Lower':    [y * 0.85 for y in yhat],
                         'Upper':    [y * 1.15 for y in yhat]})

# ─────────────────────────────────────────
# XGBoost Monthly Forecast
# ─────────────────────────────────────────
def xgb_monthly_forecast(n_months_ahead: int = 3) -> pd.DataFrame:
    """XGBoost regression forecast per month per category."""
    from sklearn.ensemble import GradientBoostingRegressor

    df = query("""
        SELECT YearMonth, Category, SUM(Sales) AS Sales,
               AVG(Discount) AS AvgDiscount, COUNT(*) AS Orders
        FROM fact_sales
        GROUP BY YearMonth, Category
        ORDER BY YearMonth
    """)
    df['YearMonth'] = pd.to_datetime(df['YearMonth'])
    df['month_num'] = df['YearMonth'].dt.month
    df['year_num']  = df['YearMonth'].dt.year

    results = []
    for cat in df['Category'].unique():
        sub = df[df['Category'] == cat].copy().sort_values('YearMonth')
        if len(sub) < 6:
            continue
        sub['lag1'] = sub['Sales'].shift(1)
        sub['lag2'] = sub['Sales'].shift(2)
        sub.dropna(inplace=True)

        X = sub[['month_num','year_num','AvgDiscount','lag1','lag2']].values
        y = sub['Sales'].values
        model = GradientBoostingRegressor(n_estimators=100, random_state=42)
        model.fit(X, y)

        last = sub.iloc[-1]
        for ahead in range(1, n_months_ahead + 1):
            nxt_month = (last['month_num'] % 12) + ahead
            if nxt_month > 12:
                nxt_month -= 12
            nxt_year  = last['year_num'] + (1 if nxt_month < last['month_num'] else 0)
            feat      = [[nxt_month, nxt_year, last['AvgDiscount'],
                          last['Sales'], last['lag1']]]
            pred      = model.predict(feat)[0]
            results.append({
                'Category': cat,
                'Month':    f"{nxt_year}-{nxt_month:02d}",
                'ForecastSales': round(pred, 2),
            })
    return pd.DataFrame(results).sort_values(['Category','Month'])

# ─────────────────────────────────────────
# Main
# ─────────────────────────────────────────
if __name__ == '__main__':
    print("Running Prophet daily forecast (next 90 days) …")
    daily = prophet_forecast(90)
    print(daily.head())
    daily.to_csv(os.path.join(os.path.dirname(__file__),
                              '..', 'reports', 'daily_forecast.csv'), index=False)

    print("\nRunning XGBoost monthly category forecast …")
    monthly = xgb_monthly_forecast(3)
    print(monthly)
    monthly.to_csv(os.path.join(os.path.dirname(__file__),
                                '..', 'reports', 'monthly_forecast.csv'), index=False)
    print("✅ Forecasts saved.")
