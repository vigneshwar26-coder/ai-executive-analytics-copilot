"""
etl/load.py  –  Load layer
Writes transformed tables into a SQLite data warehouse.
SQLite is used for portability; swap engine string for PostgreSQL in production.
"""
import os
import pandas as pd
from sqlalchemy import create_engine, text

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'database', 'warehouse.db')
ENGINE  = None

def get_engine():
    global ENGINE
    if ENGINE is None:
        os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
        ENGINE = create_engine(f'sqlite:///{DB_PATH}', echo=False)
    return ENGINE

def load_table(df: pd.DataFrame, table_name: str, if_exists: str = 'replace'):
    engine = get_engine()
    df.to_sql(table_name, engine, if_exists=if_exists, index=False)
    print(f"[LOAD] {table_name:<20} : {len(df):,} rows → warehouse.db")

def load_all(transformed: dict):
    print("[LOAD] Writing to SQLite Data Warehouse …")
    load_table(transformed['dim_date'],      'dim_date')
    load_table(transformed['dim_customer'],  'dim_customer')
    load_table(transformed['dim_product'],   'dim_product')
    load_table(transformed['dim_store'],     'dim_store')
    load_table(transformed['fact_sales'],    'fact_sales')
    load_table(transformed['fact_inventory'],'fact_inventory')
    print("[LOAD] ✅ All tables loaded successfully.")

def query(sql: str) -> pd.DataFrame:
    """Execute a SQL string and return a DataFrame."""
    return pd.read_sql(sql, get_engine())
