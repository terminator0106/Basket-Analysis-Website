#!/usr/bin/env python
import urllib.request
import json

tests = {
    "warehouse_status": ("GET", "http://localhost:8000/warehouse/status"),
    "dashboard_summary": ("GET", "http://localhost:8000/dashboard/summary"),
    "olap_rollup": ("GET", "http://localhost:8000/olap/rollup"),
    "olap_slice_2016": ("GET", "http://localhost:8000/olap/slice?year=2016"),
    "olap_dice": ("GET", "http://localhost:8000/olap/dice?country=United%20States"),
    "olap_drilldown": ("GET", "http://localhost:8000/olap/drilldown?country=United%20States"),
}

print("=" * 70)
print("COMPREHENSIVE BACKEND TEST SUITE")
print("=" * 70)

for test_name, (method, url) in tests.items():
    print(f"\n[TEST] {test_name}")
    print(f"  URL: {url}")
    try:
        req = urllib.request.Request(url, method=method)
        req.add_header('User-Agent', 'Test')
        with urllib.request.urlopen(req, timeout=5) as response:
            data = json.loads(response.read().decode('utf-8'))
            
            if isinstance(data, list):
                print(f"  ✓ SUCCESS - Returned {len(data)} records")
                if len(data) > 0:
                    print(f"    Sample: {data[0]}")
            elif isinstance(data, dict):
                if 'error' in data:
                    print(f"  ✗ ERROR - {data['error']}")
                else:
                    key_count = len(data)
                    print(f"  ✓ SUCCESS - Got {key_count} fields")
                    print(f"    Keys: {', '.join(list(data.keys())[:5])}")
            else:
                print(f"  ✓ SUCCESS - {type(data).__name__}")
    except urllib.error.HTTPError as e:
        print(f"  ✗ HTTP {e.code}")
        try:
            error_data = json.loads(e.read().decode('utf-8'))
            print(f"    Error: {error_data}")
        except:
            pass
    except Exception as e:
        print(f"  ✗ EXCEPTION: {str(e)[:100]}")

print("\n" + "=" * 70)
print("TEST SUITE COMPLETE")
print("=" * 70)
