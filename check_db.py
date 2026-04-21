#!/usr/bin/env python
from sqlalchemy import create_engine, text

engine = create_engine('mysql+mysqlconnector://root:Dmm%402005@localhost/retail_dw')

with engine.connect() as conn:
    # Check locations
    result = conn.execute(text("SELECT DISTINCT country, city FROM dim_location LIMIT 10"))
    print("=== Locations in database ===")
    for row in result:
        print(f"Country: {row[0]}, City: {row[1]}")
    
    # Check count
    result = conn.execute(text("SELECT COUNT(*) FROM dim_location"))
    count = result.scalar()
    print(f"\nTotal locations: {count}")
    
    # Check products
    result = conn.execute(text("SELECT COUNT(*) FROM dim_product"))
    print(f"Total products: {result.scalar()}")
    
    # Check customers
    result = conn.execute(text("SELECT COUNT(*) FROM dim_customer"))
    print(f"Total customers: {result.scalar()}")
    
    # Check top product by quantity
    result = conn.execute(text("""
        SELECT dp.product_name, SUM(fs.quantity) as total_qty
        FROM fact_sales fs
        JOIN dim_product dp ON fs.product_id = dp.product_id
        GROUP BY dp.product_name
        ORDER BY total_qty DESC
        LIMIT 5
    """))
    print("\n=== Top products by quantity ===")
    for row in result:
        print(f"{row[0]}: {row[1]}")
