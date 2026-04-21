#!/usr/bin/env python
import sys
sys.path.insert(0, '/root/projects/CIAP/backend')

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.services.mining_service import MiningService
import time

print("\n=== TESTING MINING SERVICE DIRECTLY ===\n")

engine = create_engine('mysql+mysqlconnector://root:Dmm%402005@localhost/retail_dw')
SessionLocal = sessionmaker(bind=engine)
db = SessionLocal()

try:
    # Test with different support levels
    for support in [0.002, 0.001, 0.0005]:
        print(f"Testing with min_support={support}...")
        start = time.time()
        result = MiningService.run_apriori(db, min_support=support)
        elapsed = time.time() - start
        
        itemsets = result.get('frequent_itemsets', [])
        rules = result.get('rules', [])
        stats = result.get('stats', {})
        
        print(f"  Time: {elapsed:.2f}s")
        print(f"  Frequent Itemsets: {len(itemsets)}")
        print(f"  Rules: {len(rules)}")
        print(f"  Stats: {stats}")
        
        if len(itemsets) > 0:
            print(f"  Sample itemset: {itemsets[0]}")
            break
        print()
finally:
    db.close()
