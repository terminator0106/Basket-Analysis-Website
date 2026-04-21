#!/usr/bin/env python3
"""Comprehensive test of all dashboard components"""
import requests
import json

BASE_URL = 'http://localhost:8000'

print('='*60)
print('COMPREHENSIVE DASHBOARD COMPONENT TEST')
print('='*60)

# Test 1: Dashboard Overview
print('\n1. DASHBOARD OVERVIEW')
print('-'*40)
try:
    res = requests.get(f'{BASE_URL}/dashboard/summary')
    if res.status_code == 200:
        data = res.json()
        print(f'✓ Summary endpoint working')
        print(f'  - Total Revenue: ${data.get("total_revenue", 0):,.0f}')
        print(f'  - Total Transactions: {data.get("total_transactions", 0):,}')
        print(f'  - Top Product: {data.get("top_selling_product", "N/A")}')
        print(f'  - Active Regions: {data.get("active_regions", 0)}')
except Exception as e:
    print(f'✗ Summary endpoint failed: {e}')

# Test 2: OLAP - Revenue Insights (Slice 2016)
print('\n2. REVENUE INSIGHTS (OLAP Slice 2016)')
print('-'*40)
try:
    res = requests.get(f'{BASE_URL}/olap/slice?year=2016')
    if res.status_code == 200:
        data = res.json()
        print(f'✓ OLAP Slice endpoint working')
        print(f'  - Months returned: {len(data)}')
        if data:
            total_sales = sum(d.get('total_sales', 0) for d in data)
            print(f'  - Total 2016 Sales: ${total_sales:,.0f}')
            print(f'  - First month: M{data[0]["dimension_value"]} (Sales: ${data[0]["total_sales"]:,.0f})')
except Exception as e:
    print(f'✗ OLAP Slice endpoint failed: {e}')

# Test 3: OLAP - Dimension Analysis (Same data)
print('\n3. DIMENSION ANALYSIS (OLAP Slice 2016)')
print('-'*40)
try:
    res = requests.get(f'{BASE_URL}/olap/slice?year=2016')
    if res.status_code == 200:
        data = res.json()
        print(f'✓ Dimension analysis data available')
        if data:
            total_qty = sum(d.get('total_quantity', 0) for d in data)
            print(f'  - Total 2016 Quantity: {total_qty:,} units')
except Exception as e:
    print(f'✗ Dimension analysis failed: {e}')

# Test 4: OLAP Operations
print('\n4. OLAP OPERATIONS')
print('-'*40)
operations = [
    ('Rollup (All Years)', f'{BASE_URL}/olap/rollup'),
    ('Dice (UK+PAPER)', f'{BASE_URL}/olap/dice?country=United%20Kingdom&product=PAPER'),
    ('Drilldown (2016+Location)', f'{BASE_URL}/olap/drilldown?year=2016&location=country'),
]

for name, url in operations:
    try:
        res = requests.get(url)
        if res.status_code == 200:
            data = res.json()
            count = len(data) if isinstance(data, list) else 1
            print(f'✓ {name}: {count} results')
    except Exception as e:
        print(f'✗ {name} failed: {e}')

# Test 5: Reports
print('\n5. REPORTS SYSTEM')
print('-'*40)
reports = [
    ('Top Products', '/reports/top-products'),
    ('Top Customers', '/reports/top-customers'),
    ('Sales by Location', '/reports/sales-by-location'),
    ('Monthly Trends', '/reports/monthly-trends'),
    ('Category Performance', '/reports/category-performance'),
]

for name, endpoint in reports:
    try:
        res = requests.get(f'{BASE_URL}{endpoint}')
        if res.status_code == 200:
            data = res.json()
            count = len(data) if isinstance(data, list) else 1
            print(f'✓ {name}: {count} results')
    except Exception as e:
        print(f'✗ {name} failed: {e}')

# Test 6: Mining
print('\n6. DATA MINING (APRIORI)')
print('-'*40)
try:
    res = requests.get(f'{BASE_URL}/mining/apriori?min_support=0.002', timeout=15)
    if res.status_code == 200:
        data = res.json()
        print(f'✓ Mining endpoint working')
        print(f'  - Frequent Itemsets: {len(data.get("frequent_itemsets", []))}')
        print(f'  - Association Rules: {len(data.get("rules", []))}')
except Exception as e:
    print(f'✗ Mining endpoint failed: {e}')

print('\n' + '='*60)
print('TEST COMPLETE')
print('='*60)
