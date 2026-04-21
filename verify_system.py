#!/usr/bin/env python
"""
COMPREHENSIVE SYSTEM VERIFICATION
Tests all components of the retail data warehouse
"""
import urllib.request
import json
from datetime import datetime

print("\n" + "="*80)
print("RETAIL DATA WAREHOUSE - COMPREHENSIVE SYSTEM VERIFICATION")
print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print("="*80)

# Test data
tests = {
    "WAREHOUSE": {
        "status": ("GET", "http://localhost:8000/warehouse/status"),
    },
    "DASHBOARD": {
        "summary": ("GET", "http://localhost:8000/dashboard/summary"),
    },
    "OLAP_OPERATIONS": {
        "rollup": ("GET", "http://localhost:8000/olap/rollup"),
        "slice_2016": ("GET", "http://localhost:8000/olap/slice?year=2016"),
        "dice_us": ("GET", "http://localhost:8000/olap/dice?country=United%20States"),
    },
}

results = {
    "total": 0,
    "passed": 0,
    "failed": 0,
    "errors": []
}

for category, endpoints in tests.items():
    print(f"\n{'─'*80}")
    print(f"  {category}")
    print(f"{'─'*80}")
    
    for endpoint_name, (method, url) in endpoints.items():
        results["total"] += 1
        
        try:
            req = urllib.request.Request(url, method=method)
            req.add_header('User-Agent', 'VerificationTest')
            with urllib.request.urlopen(req, timeout=5) as response:
                data = json.loads(response.read().decode('utf-8'))
                
                # Determine status
                status = "✓ PASS"
                results["passed"] += 1
                
                # Extract summary based on type
                if isinstance(data, dict):
                    if 'error' in data:
                        status = "✗ FAIL"
                        results["failed"] += 1
                        results["errors"].append(f"{endpoint_name}: {data['error']}")
                    summary = f"{len(data)} fields"
                elif isinstance(data, list):
                    summary = f"{len(data)} records"
                else:
                    summary = str(type(data).__name__)
                
                print(f"  {status:10} {endpoint_name:25} → {summary}")
                
        except urllib.error.HTTPError as e:
            status = "✗ FAIL"
            results["failed"] += 1
            print(f"  {status:10} {endpoint_name:25} → HTTP {e.code}")
            results["errors"].append(f"{endpoint_name}: HTTP {e.code}")
        except Exception as e:
            status = "✗ FAIL"
            results["failed"] += 1
            error_msg = str(e)[:50]
            print(f"  {status:10} {endpoint_name:25} → {error_msg}")
            results["errors"].append(f"{endpoint_name}: {error_msg}")

# Print summary
print(f"\n{'='*80}")
print("  SUMMARY")
print(f"{'='*80}")
print(f"  Total Tests:     {results['total']}")
print(f"  Passed:          {results['passed']} ✓")
print(f"  Failed:          {results['failed']} ✗")
print(f"  Success Rate:    {(results['passed']/results['total']*100):.1f}%")

if results["errors"]:
    print(f"\n  Errors:")
    for error in results["errors"]:
        print(f"    • {error}")

print(f"\n{'='*80}")
if results["failed"] == 0:
    print("  ✓ ALL SYSTEMS OPERATIONAL")
else:
    print(f"  ✗ {results['failed']} SYSTEM(S) NEED ATTENTION")
print(f"{'='*80}\n")
