"""
etl/extract.py  –  Extract layer
Reads raw CSV files (simulating ERP / CRM / SAP / Oracle sources)
"""
import pandas as pd
import os

DATA_DIR = os.path.join(os.path.dirname(__file__), '..', 'data')

def extract_sales() -> pd.DataFrame:
    path = os.path.join(DATA_DIR, 'sales.csv')
    df   = pd.read_csv(path, parse_dates=['OrderDate'])
    print(f"[EXTRACT] sales        : {len(df):,} rows")
    return df

def extract_customers() -> pd.DataFrame:
    path = os.path.join(DATA_DIR, 'customers.csv')
    df   = pd.read_csv(path)
    print(f"[EXTRACT] customers    : {len(df):,} rows")
    return df

def extract_products() -> pd.DataFrame:
    path = os.path.join(DATA_DIR, 'products.csv')
    df   = pd.read_csv(path)
    print(f"[EXTRACT] products     : {len(df):,} rows")
    return df

def extract_stores() -> pd.DataFrame:
    path = os.path.join(DATA_DIR, 'stores.csv')
    df   = pd.read_csv(path)
    print(f"[EXTRACT] stores       : {len(df):,} rows")
    return df

def extract_inventory() -> pd.DataFrame:
    path = os.path.join(DATA_DIR, 'inventory.csv')
    df   = pd.read_csv(path)
    print(f"[EXTRACT] inventory    : {len(df):,} rows")
    return df

def extract_all() -> dict:
    return {
        'sales':     extract_sales(),
        'customers': extract_customers(),
        'products':  extract_products(),
        'stores':    extract_stores(),
        'inventory': extract_inventory(),
    }
