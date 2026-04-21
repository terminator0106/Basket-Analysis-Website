from sqlalchemy import create_engine, text

engine = create_engine('mysql+mysqlconnector://root:Dmm%402005@localhost/retail_dw')

with engine.connect() as conn:
    # Find products that appear together in same transaction
    result = conn.execute(text("""
        SELECT 
            dp1.product_name as product_1,
            dp2.product_name as product_2,
            COUNT(DISTINCT fs1.transaction_id) as co_occurrence_count
        FROM fact_sales fs1
        JOIN fact_sales fs2 ON fs1.transaction_id = fs2.transaction_id 
            AND fs1.product_id < fs2.product_id
        JOIN dim_product dp1 ON fs1.product_id = dp1.product_id
        JOIN dim_product dp2 ON fs2.product_id = dp2.product_id
        GROUP BY fs1.product_id, fs2.product_id
        HAVING co_occurrence_count >= 2
        ORDER BY co_occurrence_count DESC
        LIMIT 20
    """))
    
    print("=== TOP PRODUCT CO-OCCURRENCES ===\n")
    for row in result:
        support = (row[2] / 5009) * 100
        print(f"{row[0]:30} + {row[1]:30} | Count: {row[2]:3} | Support: {support:.2f}%")
