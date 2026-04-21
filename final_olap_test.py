#!/usr/bin/env python3
"""Final test of OLAP operations"""
import requests

print('=' * 70)
print('FINAL OLAP OPERATIONS TEST')
print('=' * 70)

tests = [
    ('Rollup (All Years)', '/olap/rollup'),
    ('Slice 2011 (12 months)', '/olap/slice?year=2011'),
    ('Dice UK/Paper', '/olap/dice?country=United%20Kingdom&product=PAPER'),
    ('Drilldown UK', '/olap/drilldown?country=United%20Kingdom'),
]

all_pass = True

for name, endpoint in tests:
    print(f'\n[TEST] {name}')
    try:
        res = requests.get(f'http://localhost:8000{endpoint}', timeout=5)
        data = res.json() if res.status_code == 200 else None
        
        if isinstance(data, list) and len(data) > 0:
            print(f'✓ PASS - {len(data)} results returned')
        elif isinstance(data, list) and len(data) == 0:
            print(f'✗ FAIL - No data returned (empty list)')
            all_pass = False
        else:
            print(f'✗ FAIL - Status {res.status_code}')
            all_pass = False
    except Exception as e:
        print(f'✗ FAIL - {e}')
        all_pass = False

print(f'\n' + '=' * 70)
if all_pass:
    print('✓ ALL TESTS PASSED - OLAP OPERATIONS WORKING')
else:
    print('⚠ SOME TESTS FAILED')
print('=' * 70)
