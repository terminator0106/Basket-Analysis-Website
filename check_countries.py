from sqlalchemy import create_engine, text

engine = create_engine('mysql+mysqlconnector://root:Dmm%402005@localhost/retail_dw')

with engine.connect() as conn:
    result = conn.execute(text("SELECT DISTINCT country FROM dim_location ORDER BY country"))
    print('=== Countries ===')
    countries = [row[0] for row in result]
    for c in countries:
        print(c)
    print(f"Total: {len(countries)}")
