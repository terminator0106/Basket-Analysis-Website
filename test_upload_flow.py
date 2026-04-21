#!/usr/bin/env python3
"""Test complete upload flow after warehouse.py fix"""
import requests
import pandas as pd
import os

print("=" * 70)
print("TESTING COMPLETE UPLOAD FLOW")
print("=" * 70)

# Create a test CSV file
print("\n[1] Creating test CSV file...")
test_data = {
    'Order_ID': [1001, 1002, 1003],
    'Product_Name': ['Widget A', 'Widget B', 'Gadget X'],
    'Customer_Name': ['John Doe', 'Jane Smith', 'Bob Johnson'],
    'Quantity': [5, 10, 3],
    'Unit_Price': [100.50, 200.75, 150.00],
    'Country': ['United States', 'Canada', 'United Kingdom'],
    'City': ['New York', 'Toronto', 'London'],
    'Order_Date': ['2024-01-15', '2024-02-20', '2024-03-10']
}
df = pd.DataFrame(test_data)
test_file_path = 'backend/uploads/test_upload.csv'
os.makedirs(os.path.dirname(test_file_path), exist_ok=True)
df.to_csv(test_file_path, index=False)
print(f"✓ Test CSV created: {test_file_path}")
print(f"  Rows: {len(df)}, Columns: {list(df.columns)}")

# Test 1: Upload endpoint
print("\n[2] Testing /upload endpoint...")
try:
    with open(test_file_path, 'rb') as f:
        files = {'file': ('test_upload.csv', f)}
        res = requests.post('http://localhost:8000/upload', files=files, timeout=10)
    
    if res.status_code == 200:
        data = res.json()
        print(f"✓ Status: {res.status_code}")
        print(f"  Filename: {data['filename']}")
        print(f"  Row Count: {data['row_count']}")
        print(f"  Columns: {data['columns']}")
    else:
        print(f"✗ Status: {res.status_code}")
        print(f"  Response: {res.text[:200]}")
except Exception as e:
    print(f"✗ Error: {e}")

# Test 2: Warehouse build endpoint with query parameter
print("\n[3] Testing /warehouse/build endpoint (query parameter)...")
try:
    res = requests.post('http://localhost:8000/warehouse/build?filename=test_upload.csv', timeout=30)
    if res.status_code == 200:
        data = res.json()
        print(f"✓ Status: {res.status_code}")
        print(f"  Message: {data['message']}")
        print(f"  Rows Processed: {data['details']['total_rows_inserted']}")
    else:
        print(f"✗ Status: {res.status_code}")
        print(f"  Response: {res.text[:300]}")
except Exception as e:
    print(f"✗ Error: {e}")

# Test 3: Verify warehouse status updated
print("\n[4] Verifying warehouse status...")
try:
    res = requests.get('http://localhost:8000/warehouse/status', timeout=5)
    if res.status_code == 200:
        data = res.json()
        print(f"✓ Status: {res.status_code}")
        print(f"  Is Populated: {data['is_populated']}")
        print(f"  Current Dataset: {data['filename']}")
        print(f"  Row Count: {data['row_count']}")
    else:
        print(f"✗ Status: {res.status_code}")
except Exception as e:
    print(f"✗ Error: {e}")

print("\n" + "=" * 70)
print("✓ UPLOAD FLOW TEST COMPLETE")
print("=" * 70)
