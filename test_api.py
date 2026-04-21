#!/usr/bin/env python
import sys
import json

# Test 1: Upload and warehouse load
print("\n=== TEST 1: Upload CSV and Load Warehouse ===")
csv_path = r'Sample - Superstore.csv'

# Manually make HTTP request without requests library
import urllib.request
import urllib.error
import mimetypes

def upload_file(filepath, url):
    with open(filepath, 'rb') as f:
        data = f.read()
    
    # Create multipart form data
    import uuid
    boundary = str(uuid.uuid4())
    body = b''
    body += b'--' + boundary.encode() + b'\r\n'
    body += b'Content-Disposition: form-data; name="file"; filename="Sample - Superstore.csv"\r\n'
    body += b'Content-Type: text/csv\r\n'
    body += b'\r\n'
    body += data
    body += b'\r\n--' + boundary.encode() + b'--\r\n'
    
    req = urllib.request.Request(url, data=body)
    req.add_header('Content-Type', f'multipart/form-data; boundary={boundary}')
    
    try:
        with urllib.request.urlopen(req) as response:
            result = response.read().decode('utf-8')
            return response.status, json.loads(result)
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode('utf-8'))

status, response = upload_file(csv_path, 'http://localhost:8000/upload/dataset')
print(f"Status: {status}")
print(f"Response: {json.dumps(response, indent=2)}")

# Test 2: Check warehouse status
print("\n=== TEST 2: Get Warehouse Status ===")
try:
    with urllib.request.urlopen('http://localhost:8000/warehouse/status') as response:
        status_data = json.loads(response.read().decode('utf-8'))
        print(json.dumps(status_data, indent=2))
except Exception as e:
    print(f"Error: {e}")

# Test 3: Dashboard summary
print("\n=== TEST 3: Get Dashboard Summary ===")
try:
    with urllib.request.urlopen('http://localhost:8000/dashboard/summary') as response:
        dashboard_data = json.loads(response.read().decode('utf-8'))
        print(json.dumps(dashboard_data, indent=2))
except Exception as e:
    print(f"Error: {e}")

# Test 4: OLAP slice
print("\n=== TEST 4: OLAP Slice Query ===")
try:
    with urllib.request.urlopen('http://localhost:8000/olap/slice?year=2016') as response:
        olap_data = json.loads(response.read().decode('utf-8'))
        print(json.dumps(olap_data[:5] if len(olap_data) > 5 else olap_data, indent=2))
except Exception as e:
    print(f"Error: {e}")

# Test 5: Mining apriori
print("\n=== TEST 5: Apriori Mining ===")
try:
    with urllib.request.urlopen('http://localhost:8000/mining/apriori?min_support=0.05') as response:
        mining_data = json.loads(response.read().decode('utf-8'))
        print(json.dumps({
            'frequent_itemsets_count': len(mining_data.get('frequent_itemsets', [])),
            'rules_count': len(mining_data.get('rules', [])),
            'sample_itemsets': mining_data.get('frequent_itemsets', [])[:3] if mining_data.get('frequent_itemsets') else []
        }, indent=2))
except Exception as e:
    print(f"Error: {e}")
