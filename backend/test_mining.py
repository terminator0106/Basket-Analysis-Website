from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.services.mining_service import MiningService
import time
import json

engine = create_engine('mysql+mysqlconnector://root:Dmm%402005@localhost/retail_dw')
SessionLocal = sessionmaker(bind=engine)
db = SessionLocal()

print('Testing mining with support=0.002...')
start = time.time()
result = MiningService.run_apriori(db, min_support=0.002)
elapsed = time.time() - start

print(f'Time: {elapsed:.2f}s')
print(f'Itemsets: {len(result.get("frequent_itemsets", []))}')
print(f'Rules: {len(result.get("rules", []))}')
print(f'Stats: {json.dumps(result.get("stats", {}), indent=2)}')

if result.get('frequent_itemsets'):
    print(f'\nSample itemset: {result["frequent_itemsets"][0]}')
if result.get('rules'):
    print(f'Sample rule: {result["rules"][0]}')

db.close()
