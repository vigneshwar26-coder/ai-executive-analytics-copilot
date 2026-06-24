"""
etl/transform.py  –  Transform layer
Cleans, enriches, and shapes data into Star-Schema dimension / fact tables.
"""
import pandas as pd
import numpy as np

# ─────────────────────────────────────────────────────────────────────────────
# Dimension: Date
# ─────────────────────────────────────────────────────────────────────────────
def build_dim_date(sales: pd.DataFrame) -> pd.DataFrame:
    dates = pd.date_range(sales['OrderDate'].min(), sales['OrderDate'].max(), freq='D')
    df = pd.DataFrame({'FullDate': dates})
    df['DateKey']     = df['FullDate'].dt.strftime('%Y%m%d').astype(int)
    df['Year']        = df['FullDate'].dt.year
    df['Quarter']     = df['FullDate'].dt.quarter
    df['Month']       = df['FullDate'].dt.month
    df['MonthName']   = df['FullDate'].dt.strftime('%B')
    df['Week']        = df['FullDate'].dt.isocalendar().week.astype(int)
    df['DayOfWeek']   = df['FullDate'].dt.day_name()
    df['IsWeekend']   = df['FullDate'].dt.weekday >= 5
    df['IsHoliday']   = df['Month'].isin([10, 11]) & df['FullDate'].dt.day.isin(range(1, 26))
    df['YearMonth']   = df['FullDate'].dt.to_period('M').astype(str)
    return df[['DateKey','FullDate','Year','Quarter','Month','MonthName',
               'Week','DayOfWeek','IsWeekend','IsHoliday','YearMonth']]

# ─────────────────────────────────────────────────────────────────────────────
# Dimension: Customer
# ─────────────────────────────────────────────────────────────────────────────
def build_dim_customer(customers: pd.DataFrame) -> pd.DataFrame:
    df = customers.copy()
    # clean
    df['CustomerName'] = df['CustomerName'].str.strip().str.title()
    df['Email']        = df['Email'].str.lower().str.strip()
    df['JoinDate']     = pd.to_datetime(df['JoinDate'])
    df['Tenure_days']  = (pd.Timestamp.today() - df['JoinDate']).dt.days
    df['AgeGroup']     = pd.cut(df['Age'],
                                bins=[0,25,35,45,55,100],
                                labels=['18-25','26-35','36-45','46-55','55+'])
    return df

# ─────────────────────────────────────────────────────────────────────────────
# Dimension: Product
# ─────────────────────────────────────────────────────────────────────────────
def build_dim_product(products: pd.DataFrame) -> pd.DataFrame:
    df = products.copy()
    df['ProfitMargin_pct'] = ((df['SalePrice'] - df['CostPrice']) / df['SalePrice'] * 100).round(2)
    df['PriceRange']       = pd.cut(df['SalePrice'],
                                    bins=[0, 500, 2000, 5000, 100000],
                                    labels=['Budget','Mid-range','Premium','Luxury'])
    return df

# ─────────────────────────────────────────────────────────────────────────────
# Dimension: Store
# ─────────────────────────────────────────────────────────────────────────────
def build_dim_store(stores: pd.DataFrame) -> pd.DataFrame:
    df = stores.copy()
    df['OpenDate']     = pd.to_datetime(df['OpenDate'])
    df['StoreAge_yrs'] = ((pd.Timestamp.today() - df['OpenDate']).dt.days / 365).round(1)
    df['SizeCategory'] = pd.cut(df['Size_sqft'],
                                bins=[0, 5000, 10000, 20000],
                                labels=['Small','Medium','Large'])
    return df

# ─────────────────────────────────────────────────────────────────────────────
# Fact: Sales
# ─────────────────────────────────────────────────────────────────────────────
def build_fact_sales(sales: pd.DataFrame, dim_date: pd.DataFrame) -> pd.DataFrame:
    df = sales.copy()
    # drop nulls
    df.dropna(subset=['OrderDate','Sales','Profit'], inplace=True)
    # DateKey
    df['DateKey'] = df['OrderDate'].dt.strftime('%Y%m%d').astype(int)
    # derived
    df['ProfitMargin'] = (df['Profit'] / df['Sales'].replace(0, np.nan) * 100).round(2)
    df['Revenue']      = df['Sales']    # alias
    df['Year']         = df['OrderDate'].dt.year
    df['Month']        = df['OrderDate'].dt.month
    df['YearMonth']    = df['OrderDate'].dt.to_period('M').astype(str)
    df['Quarter']      = df['OrderDate'].dt.quarter
    return df

# ─────────────────────────────────────────────────────────────────────────────
# Fact: Inventory
# ─────────────────────────────────────────────────────────────────────────────
def build_fact_inventory(inventory: pd.DataFrame) -> pd.DataFrame:
    df = inventory.copy()
    df['StockStatus'] = df.apply(
        lambda r: 'Out of Stock' if r['StockQuantity'] == 0
                  else ('Low Stock' if r['LowStock'] else 'In Stock'), axis=1)
    return df

# ─────────────────────────────────────────────────────────────────────────────
# Orchestrate
# ─────────────────────────────────────────────────────────────────────────────
def transform_all(raw: dict) -> dict:
    print("[TRANSFORM] Building dimension tables …")
    dim_date     = build_dim_date(raw['sales'])
    dim_customer = build_dim_customer(raw['customers'])
    dim_product  = build_dim_product(raw['products'])
    dim_store    = build_dim_store(raw['stores'])

    print("[TRANSFORM] Building fact tables …")
    fact_sales     = build_fact_sales(raw['sales'], dim_date)
    fact_inventory = build_fact_inventory(raw['inventory'])

    print("[TRANSFORM] Done.")
    return {
        'dim_date':      dim_date,
        'dim_customer':  dim_customer,
        'dim_product':   dim_product,
        'dim_store':     dim_store,
        'fact_sales':    fact_sales,
        'fact_inventory': fact_inventory,
    }
