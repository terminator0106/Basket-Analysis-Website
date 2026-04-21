import requests
import json

# Test the mining endpoint
print("=== TESTING MINING ENDPOINT ===\n")

response = requests.get("http://localhost:8000/mining/apriori?min_support=0.002")
print(f"Status: {response.status_code}")

data = response.json()
print(f"Itemsets: {data['stats']['itemsets_count']}")
print(f"Rules: {data['stats']['rules_count']}")

if data['frequent_itemsets']:
    print(f"\nSample Itemsets:")
    for item in data['frequent_itemsets'][:3]:
        print(f"  {item['itemsets'][0][:40]}: {item['support']:.4f}")

if data['rules']:
    print(f"\nSample Rules:")
    for rule in data['rules'][:3]:
        ant = rule['antecedents'][0][:30] if len(rule['antecedents'][0]) > 30 else rule['antecedents'][0]
        cons = rule['consequents'][0][:30] if len(rule['consequents'][0]) > 30 else rule['consequents'][0]
        print(f"  {ant} → {cons}")
        print(f"    Confidence: {rule['confidence']:.2%}, Lift: {rule['lift']:.2f}")
else:
    print("No rules found")
