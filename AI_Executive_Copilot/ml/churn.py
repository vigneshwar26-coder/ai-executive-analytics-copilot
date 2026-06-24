"""
ml/churn.py  –  Customer Churn Prediction + RFM Segmentation
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')

from etl.load import query

# ─────────────────────────────────────────
# RFM Segmentation
# ─────────────────────────────────────────
def rfm_segments() -> pd.DataFrame:
    df = query("""
        SELECT CustomerID,
               MAX(OrderDate)  AS LastOrder,
               COUNT(DISTINCT OrderID) AS Frequency,
               SUM(Sales)      AS Monetary
        FROM fact_sales
        GROUP BY CustomerID
    """)
    df['LastOrder'] = pd.to_datetime(df['LastOrder'])
    today           = df['LastOrder'].max()
    df['Recency']   = (today - df['LastOrder']).dt.days

    # Score 1-5 each dimension
    df['R_score'] = pd.qcut(df['Recency'],   5, labels=[5,4,3,2,1]).astype(int)
    df['F_score'] = pd.qcut(df['Frequency'].rank(method='first'), 5, labels=[1,2,3,4,5]).astype(int)
    df['M_score'] = pd.qcut(df['Monetary'],  5, labels=[1,2,3,4,5]).astype(int)
    df['RFM']     = df['R_score'] * 100 + df['F_score'] * 10 + df['M_score']

    def segment(row):
        r, f, m = row['R_score'], row['F_score'], row['M_score']
        if r >= 4 and f >= 4: return 'Champions'
        if r >= 3 and f >= 3: return 'Loyal'
        if r >= 4 and f <= 2: return 'New Customers'
        if r <= 2 and f >= 3: return 'At Risk'
        if r <= 2 and f <= 2: return 'Lost'
        return 'Potential'

    df['Segment'] = df.apply(segment, axis=1)
    return df

# ─────────────────────────────────────────
# Churn Prediction
# ─────────────────────────────────────────
def churn_prediction() -> pd.DataFrame:
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.preprocessing import LabelEncoder
    from sklearn.model_selection import train_test_split
    from sklearn.metrics import classification_report

    # Build features
    df = query("""
        SELECT f.CustomerID,
               COUNT(DISTINCT f.OrderID) AS TotalOrders,
               SUM(f.Sales)              AS TotalRevenue,
               AVG(f.Sales)              AS AvgOrderValue,
               AVG(f.Discount)           AS AvgDiscount,
               MAX(f.OrderDate)          AS LastOrder,
               MIN(f.OrderDate)          AS FirstOrder,
               COUNT(DISTINCT f.Category) AS CategoriesBought,
               c.Segment AS CustomerSegment,
               c.Age, c.Gender
        FROM fact_sales f
        JOIN dim_customer c ON f.CustomerID = c.CustomerID
        GROUP BY f.CustomerID
    """)
    df['LastOrder']  = pd.to_datetime(df['LastOrder'])
    df['FirstOrder'] = pd.to_datetime(df['FirstOrder'])
    today            = df['LastOrder'].max()
    df['DaysSinceLast']  = (today - df['LastOrder']).dt.days
    df['CustomerAgeDays'] = (today - df['FirstOrder']).dt.days

    # Label: churned if no purchase in last 90 days
    df['Churned'] = (df['DaysSinceLast'] > 90).astype(int)

    le = LabelEncoder()
    df['SegEnc'] = le.fit_transform(df['CustomerSegment'].fillna('Unknown'))
    df['GenEnc'] = le.fit_transform(df['Gender'].fillna('Unknown'))

    features = ['TotalOrders','TotalRevenue','AvgOrderValue','AvgDiscount',
                'CategoriesBought','DaysSinceLast','CustomerAgeDays',
                'Age','SegEnc','GenEnc']
    X = df[features].fillna(0)
    y = df['Churned']

    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42)
    model = RandomForestClassifier(n_estimators=200, random_state=42, class_weight='balanced')
    model.fit(X_tr, y_tr)

    df['ChurnProbability'] = model.predict_proba(X)[:, 1].round(3)
    df['ChurnRisk']        = pd.cut(df['ChurnProbability'],
                                    bins=[0, 0.3, 0.6, 1.0],
                                    labels=['Low','Medium','High'])
    print("[CHURN MODEL] Classification Report:")
    print(classification_report(y_te, model.predict(X_te)))
    return df[['CustomerID','TotalOrders','TotalRevenue','DaysSinceLast',
               'ChurnProbability','ChurnRisk']].sort_values('ChurnProbability', ascending=False)


# ─────────────────────────────────────────
# Anomaly Detection
# ─────────────────────────────────────────
def detect_anomalies() -> pd.DataFrame:
    from sklearn.ensemble import IsolationForest

    df = query("""
        SELECT date(OrderDate) AS Day,
               SUM(Sales)  AS DailySales,
               SUM(Profit) AS DailyProfit,
               COUNT(*)    AS Orders
        FROM fact_sales
        GROUP BY date(OrderDate)
        ORDER BY Day
    """)
    X = df[['DailySales','DailyProfit','Orders']].values
    iso = IsolationForest(contamination=0.05, random_state=42)
    df['AnomalyScore'] = iso.fit_predict(X)
    df['IsAnomaly']    = df['AnomalyScore'] == -1
    anomalies = df[df['IsAnomaly']].copy()
    print(f"[ANOMALY] Detected {len(anomalies)} anomaly days out of {len(df)}")
    return df

# ─────────────────────────────────────────
# Main
# ─────────────────────────────────────────
if __name__ == '__main__':
    print("Running RFM segmentation …")
    rfm = rfm_segments()
    print(rfm['Segment'].value_counts())
    rfm.to_csv('reports/rfm_segments.csv', index=False)

    print("\nRunning churn prediction …")
    churn = churn_prediction()
    print(churn.head(10))
    churn.to_csv('reports/churn_predictions.csv', index=False)

    print("\nRunning anomaly detection …")
    anom = detect_anomalies()
    print(anom[anom['IsAnomaly']].head())
    anom.to_csv('reports/anomalies.csv', index=False)
    print("✅ ML models complete.")
