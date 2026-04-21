#!/usr/bin/env python3
"""Check what years are available in the database"""
import sys
sys.path.insert(0, 'backend')

from sqlalchemy import create_engine, text
from app.core.config import settings

engine = create_engine(settings.DATABASE_URL)

with engine.connect() as conn:
    # Check available years
    result = conn.execute(text('SELECT DISTINCT year FROM dim_time ORDER BY year'))
    years = [row[0] for row in result]
    print('Available years in database:', years)
    
    # Check count of data by year
    result = conn.execute(text('''
        SELECT dt.year, COUNT(*) as count
        FROM fact_sales fs
        JOIN dim_time dt ON fs.time_id = dt.time_id
        GROUP BY dt.year
        ORDER BY dt.year
    '''))
    print('\nData count by year:')
    for year, count in result:
        print(f'  {year}: {count} records')
