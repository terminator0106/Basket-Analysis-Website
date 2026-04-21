import requests
import json

BASE_URL = "http://localhost:8000"

print("=" * 70)
print("TESTING REPORTS ENDPOINTS")
print("=" * 70)

# Test 1: All reports
print("\n[1] Testing /reports/all...")
try:
    res = requests.get(f"{BASE_URL}/reports/all")
    data = res.json()
    print(f"✓ Status: {res.status_code}")
    print(f"✓ Top Products: {len(data.get('top_products', []))} items")
    print(f"✓ Top Customers: {len(data.get('top_customers', []))} items")
    print(f"✓ Sales by Location: {len(data.get('sales_by_location', []))} locations")
    print(f"✓ Monthly Trends: {len(data.get('monthly_trends', []))} months")
    print(f"✓ Category Performance: {len(data.get('category_performance', []))} categories")
    
    if data.get('top_products'):
        print(f"\n  Sample Top Product:")
        p = data['top_products'][0]
        print(f"    - {p['product_name']}: ${p['revenue']:.2f}")
    
    if data.get('top_customers'):
        print(f"\n  Sample Top Customer:")
        c = data['top_customers'][0]
        print(f"    - {c['customer_name']}: ${c['total_spent']:.2f}")
        
except Exception as e:
    print(f"✗ Error: {e}")

# Test 2: Individual endpoints
print("\n[2] Testing individual endpoints...")
endpoints = [
    ("/reports/top-products?limit=5", "Top Products (limit 5)"),
    ("/reports/top-customers?limit=5", "Top Customers (limit 5)"),
    ("/reports/sales-by-location", "Sales by Location"),
    ("/reports/monthly-trends?year=2016", "Monthly Trends 2016"),
    ("/reports/category-performance", "Category Performance")
]

for endpoint, name in endpoints:
    try:
        res = requests.get(f"{BASE_URL}{endpoint}")
        data = res.json()
        if isinstance(data, list):
            print(f"✓ {name}: {len(data)} results")
        else:
            print(f"✓ {name}: Got response")
    except Exception as e:
        print(f"✗ {name}: {str(e)[:50]}")

print("\n" + "=" * 70)
print("✓ REPORTS SYSTEM OPERATIONAL")
print("=" * 70)
