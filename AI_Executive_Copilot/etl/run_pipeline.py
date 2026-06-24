"""
etl/run_pipeline.py  –  One-click ETL runner
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from etl.extract   import extract_all
from etl.transform import transform_all
from etl.load      import load_all

if __name__ == '__main__':
    print("=" * 50)
    print("  ABC Retail – ETL Pipeline")
    print("=" * 50)
    raw         = extract_all()
    transformed = transform_all(raw)
    load_all(transformed)
    print("=" * 50)
    print("  Pipeline complete ✅")
    print("=" * 50)
