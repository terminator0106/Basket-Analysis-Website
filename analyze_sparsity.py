from sqlalchemy import create_engine, text
import pandas as pd

engine = create_engine('mysql+mysqlconnector://root:Dmm%402005@localhost/retail_dw')

with engine.connect() as conn:
    # Check transaction distribution
    result = conn.execute(text("""
        SELECT COUNT(DISTINCT transaction_id) as unique_transactions,
               COUNT(*) as total_rows,
               COUNT(DISTINCT product_id) as unique_products
        FROM fact_sales
    """))
    row = result.fetchone()
    print("=== Dataset Statistics ===")
    print(f"Unique Transactions: {row[0]}")
    print(f"Total Rows (items in transactions): {row[1]}")
    print(f"Unique Products: {row[2]}")
    print(f"Average items per transaction: {row[1]/row[0]:.2f}")
    print(f"Sparsity: {(1 - (row[1]/(row[0]*row[2])))*100:.1f}%")
    
    # Check product frequency
    result = conn.execute(text("""
        SELECT dp.product_name, COUNT(*) as frequency
        FROM fact_sales fs
        JOIN dim_product dp ON fs.product_id = dp.product_id
        GROUP BY dp.product_id, dp.product_name
        ORDER BY frequency DESC
        LIMIT 10
    """))
    print("\n=== Top 10 Most Frequent Products ===")
    for row in result:
        support = (row[1] / 9994) * 100  # 9994 is unique transactions
        print(f"{row[0]:40} | Occurrences: {row[1]:5} | Support: {support:.2f}%")
    
    # Check what support threshold would work
    result = conn.execute(text("""
        SELECT COUNT(DISTINCT product_id) as product_count
        FROM fact_sales
        GROUP BY transaction_id
        ORDER BY product_count DESC
        LIMIT 5
    """))
    print("\n=== Transactions with Most Products ===")
    for i, row in enumerate(result, 1):
        print(f"Transaction {i}: {row[0]} products")
