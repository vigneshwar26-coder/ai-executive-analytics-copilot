"""
Data Generator for ABC Retail Pvt Ltd
Generates realistic sales, customer, product, and inventory data
"""
import pandas as pd
import numpy as np
from faker import Faker
import random
from datetime import datetime, timedelta
import os

fake = Faker('en_IN')
np.random.seed(42)
random.seed(42)

# ─────────────────────────────────────────
# Config
# ─────────────────────────────────────────
REGIONS    = ['North', 'South', 'East', 'West', 'Central']
CITIES     = {
    'North':   ['Delhi', 'Chandigarh', 'Lucknow', 'Jaipur'],
    'South':   ['Chennai', 'Bangalore', 'Hyderabad', 'Kochi'],
    'East':    ['Kolkata', 'Bhubaneswar', 'Patna', 'Guwahati'],
    'West':    ['Mumbai', 'Pune', 'Ahmedabad', 'Surat'],
    'Central': ['Indore', 'Bhopal', 'Nagpur', 'Raipur'],
}
CATEGORIES = ['Electronics', 'Clothing', 'Furniture', 'Groceries', 'Sports', 'Books', 'Toys']
SUB_CATS   = {
    'Electronics': ['Mobiles','Laptops','TVs','Cameras','Headphones'],
    'Clothing':    ['Men','Women','Kids','Accessories','Footwear'],
    'Furniture':   ['Sofas','Tables','Chairs','Beds','Wardrobes'],
    'Groceries':   ['Staples','Snacks','Beverages','Dairy','Personal Care'],
    'Sports':      ['Cricket','Football','Fitness','Outdoor','Swimming'],
    'Books':       ['Fiction','Non-Fiction','Academics','Comics','Self-Help'],
    'Toys':        ['Action','Educational','Board Games','Outdoor','Stuffed'],
}
SEGMENTS = ['Corporate', 'Consumer', 'Home Office']

START_DATE = datetime(2022, 1, 1)
END_DATE   = datetime(2024, 12, 31)

# ─────────────────────────────────────────
# 1. Customers
# ─────────────────────────────────────────
def gen_customers(n=2000):
    rows = []
    for i in range(1, n+1):
        region = random.choice(REGIONS)
        city   = random.choice(CITIES[region])
        rows.append({
            'CustomerID':   f'C{i:05d}',
            'CustomerName': fake.name(),
            'Email':        fake.email(),
            'Phone':        fake.phone_number(),
            'Segment':      random.choice(SEGMENTS),
            'Region':       region,
            'City':         city,
            'State':        city,          # simplified
            'JoinDate':     fake.date_between(start_date='-4y', end_date='-1y'),
            'Age':          random.randint(22, 65),
            'Gender':       random.choice(['Male','Female']),
        })
    return pd.DataFrame(rows)

# ─────────────────────────────────────────
# 2. Products
# ─────────────────────────────────────────
def gen_products(n=500):
    rows = []
    for i in range(1, n+1):
        cat    = random.choice(CATEGORIES)
        subcat = random.choice(SUB_CATS[cat])
        cost   = round(random.uniform(100, 15000), 2)
        margin = random.uniform(0.10, 0.45)
        price  = round(cost * (1 + margin), 2)
        rows.append({
            'ProductID':   f'P{i:04d}',
            'ProductName': f'{subcat} {fake.word().capitalize()} {random.randint(100,999)}',
            'Category':    cat,
            'SubCategory': subcat,
            'Brand':       fake.company().split()[0],
            'CostPrice':   cost,
            'SalePrice':   price,
            'Weight_kg':   round(random.uniform(0.1, 20), 2),
        })
    return pd.DataFrame(rows)

# ─────────────────────────────────────────
# 3. Stores
# ─────────────────────────────────────────
def gen_stores():
    rows = []
    sid  = 1
    for region, cities in CITIES.items():
        for city in cities:
            for _ in range(5):          # 5 stores per city  ≈ 100 total
                rows.append({
                    'StoreID':   f'S{sid:03d}',
                    'StoreName': f'{city} Store {sid}',
                    'Region':    region,
                    'City':      city,
                    'Size_sqft': random.randint(2000, 15000),
                    'OpenDate':  fake.date_between(start_date='-6y', end_date='-2y'),
                })
                sid += 1
    return pd.DataFrame(rows)

# ─────────────────────────────────────────
# 4. Sales  (≈ 50 000 rows)
# ─────────────────────────────────────────
def gen_sales(customers, products, stores, n=50000):
    rows  = []
    dates = pd.date_range(START_DATE, END_DATE, freq='D').to_list()
    cids  = customers['CustomerID'].tolist()
    pids  = products[['ProductID','SalePrice','CostPrice','Category','SubCategory']].values.tolist()
    sids  = stores[['StoreID','Region','City']].values.tolist()

    for i in range(1, n+1):
        date   = random.choice(dates)
        cid    = random.choice(cids)
        pid, sp, cp, cat, subcat = random.choice(pids)
        sid, reg, city           = random.choice(sids)
        qty      = random.randint(1, 10)

        # seasonal lift
        month    = date.month
        seasonal = 1.3 if month in [10,11,12] else (1.1 if month in [7,8] else 1.0)
        # weekday lift
        weekday  = 1.15 if date.weekday() >= 5 else 1.0
        discount = round(random.choice([0,0,0,0.05,0.10,0.15,0.20]), 2)
        sale     = round(sp * qty * seasonal * weekday * (1 - discount), 2)
        profit   = round((sp - cp) * qty * (1 - discount), 2)

        rows.append({
            'OrderID':     f'ORD{i:07d}',
            'OrderDate':   date.strftime('%Y-%m-%d'),
            'CustomerID':  cid,
            'ProductID':   pid,
            'StoreID':     sid,
            'Region':      reg,
            'City':        city,
            'Category':    cat,
            'SubCategory': subcat,
            'Quantity':    qty,
            'UnitPrice':   sp,
            'Discount':    discount,
            'Sales':       sale,
            'Profit':      profit,
            'ShipMode':    random.choice(['Standard','Express','Same Day','Two-Day']),
        })
    df = pd.DataFrame(rows)
    df['OrderDate'] = pd.to_datetime(df['OrderDate'])
    return df

# ─────────────────────────────────────────
# 5. Inventory
# ─────────────────────────────────────────
def gen_inventory(products, stores):
    rows = []
    for _, p in products.iterrows():
        for _, s in stores.iterrows():
            stock    = random.randint(0, 200)
            reorder  = random.randint(10, 30)
            rows.append({
                'ProductID':      p['ProductID'],
                'StoreID':        s['StoreID'],
                'StockQuantity':  stock,
                'ReorderLevel':   reorder,
                'LastRestocked':  fake.date_between(start_date='-6m', end_date='today'),
                'LowStock':       stock < reorder,
            })
    return pd.DataFrame(rows)

# ─────────────────────────────────────────
# Run
# ─────────────────────────────────────────
if __name__ == '__main__':
    out = os.path.dirname(__file__)
    print("Generating customers …")
    customers = gen_customers(2000)
    customers.to_csv(f'{out}/customers.csv', index=False)

    print("Generating products …")
    products  = gen_products(500)
    products.to_csv(f'{out}/products.csv', index=False)

    print("Generating stores …")
    stores    = gen_stores()
    stores.to_csv(f'{out}/stores.csv', index=False)

    print("Generating sales (50 000 rows) …")
    sales     = gen_sales(customers, products, stores, 50000)
    sales.to_csv(f'{out}/sales.csv', index=False)

    print("Generating inventory …")
    inventory = gen_inventory(products, stores)
    inventory.to_csv(f'{out}/inventory.csv', index=False)

    print(f"\n✅ Done. Files written to {out}/")
    print(f"   sales.csv       : {len(sales):,} rows")
    print(f"   customers.csv   : {len(customers):,} rows")
    print(f"   products.csv    : {len(products):,} rows")
    print(f"   stores.csv      : {len(stores):,} rows")
    print(f"   inventory.csv   : {len(inventory):,} rows")
