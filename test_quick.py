#!/usr/bin/env python
import urllib.request
import json

print("\n=== TEST 1: Dashboard Summary ===")
try:
    with urllib.request.urlopen('http://localhost:8000/dashboard/summary', timeout=5) as response:
        data = json.loads(response.read().decode('utf-8'))
        print(json.dumps(data, indent=2))
except Exception as e:
    print(f"Error: {e}")

print("\n=== TEST 2: OLAP Rollup ===")
try:
    with urllib.request.urlopen('http://localhost:8000/olap/rollup', timeout=5) as response:
        data = json.loads(response.read().decode('utf-8'))
        print(f"Found {len(data)} year(s)")
        print(json.dumps(data[:3], indent=2))
except Exception as e:
    print(f"Error: {e}")

print("\n=== TEST 3: OLAP Dice (Country)===")
try:
    with urllib.request.urlopen('http://localhost:8000/olap/dice?country=United%20States', timeout=5) as response:
        data = json.loads(response.read().decode('utf-8'))
        print(f"Found {len(data)} product(s)")
        print(json.dumps(data[:3], indent=2))
except Exception as e:
    print(f"Error: {e}")

print("\n=== TEST 4: Warehouse Status ===")
try:
    with urllib.request.urlopen('http://localhost:8000/warehouse/status', timeout=5) as response:
        data = json.loads(response.read().decode('utf-8'))
        print(json.dumps(data, indent=2))
except Exception as e:
    print(f"Error: {e}")
