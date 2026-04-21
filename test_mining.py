#!/usr/bin/env python
import urllib.request
import json
import time

print("\n=== TESTING APRIORI MINING ENDPOINT ===\n")

# Test with different support levels
support_levels = [0.05, 0.02, 0.01, 0.005]

for support in support_levels:
    url = f'http://localhost:8000/mining/apriori?min_support={support}'
    print(f"Testing with min_support={support}...")
    
    start = time.time()
    try:
        req = urllib.request.Request(url, method='GET')
        req.add_header('User-Agent', 'Test')
        with urllib.request.urlopen(req, timeout=30) as response:
            data = json.loads(response.read().decode('utf-8'))
            elapsed = time.time() - start
            
            freq_count = len(data.get('frequent_itemsets', []))
            rules_count = len(data.get('rules', []))
            error = data.get('error', None)
            
            print(f"  ✓ Response received in {elapsed:.2f}s")
            print(f"  - Frequent Itemsets: {freq_count}")
            print(f"  - Rules: {rules_count}")
            if error:
                print(f"  - Error: {error}")
            if freq_count > 0:
                print(f"  - Sample itemset: {data['frequent_itemsets'][0]}")
            if rules_count > 0:
                print(f"  - Sample rule: {data['rules'][0]}")
            print()
            break
    except Exception as e:
        elapsed = time.time() - start
        print(f"  ✗ Error: {str(e)[:100]}")
        print(f"  Elapsed: {elapsed:.2f}s")
        print()
