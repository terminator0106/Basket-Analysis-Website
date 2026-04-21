#!/usr/bin/env python3
"""Check database status and data"""
import sys
sys.path.insert(0, 'backend')

from sqlalchemy import create_engine, text
from app.core.config import settings

engine = create_engine(settings.DATABASE_URL)

print("=" * 70)
print("DATABASE STATUS CHECK")
print("=" * 70)

with engine.connect() as conn:
    # Check fact sales count
    result = conn.execute(text('SELECT COUNT(*) FROM fact_sales'))
    count = result.scalar()
    print(f"\nFact Sales Count: {count}")
    
    # Check years available
    result = conn.execute(text('SELECT DISTINCT year FROM dim_time ORDER BY year'))
    years = [row[0] for row in result]
    print(f"Available Years: {years}")
    
    # Check count by year
    result = conn.execute(text('''
        SELECT dt.year, COUNT(*) as count
        FROM fact_sales fs
        JOIN dim_time dt ON fs.time_id = dt.time_id
        GROUP BY dt.year
        ORDER BY dt.year
    '''))
    print("\nData by Year:")
    for year, cnt in result:
        print(f"  {year}: {cnt} records")
    
    # Check dimensions count
    result = conn.execute(text('SELECT COUNT(*) FROM dim_product'))
    prod_count = result.scalar()
    result = conn.execute(text('SELECT COUNT(*) FROM dim_customer'))
    cust_count = result.scalar()
    result = conn.execute(text('SELECT COUNT(*) FROM dim_location'))
    loc_count = result.scalar()
    
    print(f"\nDimensions:")
    print(f"  Products: {prod_count}")
    print(f"  Customers: {cust_count}")
    print(f"  Locations: {loc_count}")
    
    # Check if category is populated
    result = conn.execute(text('SELECT COUNT(DISTINCT category) FROM dim_product WHERE category IS NOT NULL'))
    cat_count = result.scalar()
    print(f"  Product Categories (populated): {cat_count}")
