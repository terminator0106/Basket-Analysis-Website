from sqlalchemy import create_engine, text, update, func
from sqlalchemy.orm import sessionmaker
from app.models.sales import DimProduct

engine = create_engine('mysql+mysqlconnector://root:Dmm%402005@localhost/retail_dw')
Session = sessionmaker(bind=engine)
db = Session()

# Define category keywords mapping
category_keywords = {
    'Office Supplies': ['staples', 'binder', 'paper', 'pencil', 'pen', 'clip', 'envelope', 'folder', 'desk', 'organizer'],
    'Furniture': ['chair', 'table', 'desk', 'cabinet', 'shelving', 'bookcase', 'bench', 'stool'],
    'Electronics': ['charger', 'cable', 'keyboard', 'mouse', 'monitor', 'laptop', 'computer', 'screen', 'phone'],
    'Appliances': ['copier', 'printer', 'scanner', 'machine', 'refrigerator', 'microwave'],
    'Accessories': ['case', 'cover', 'holder', 'stand', 'mount', 'bag', 'pad'],
    'Art Supplies': ['marker', 'crayon', 'highlighter', 'paint', 'brush', 'canvas', 'sketch'],
    'Books & Media': ['book', 'magazine', 'journal', 'planner', 'dvd', 'cd'],
    'General': []  # Default category
}

def get_category(product_name):
    """Assign category based on product name keywords"""
    product_lower = product_name.lower()
    
    for category, keywords in category_keywords.items():
        if category == 'General':
            continue
        for keyword in keywords:
            if keyword in product_lower:
                return category
    
    return 'General'

# Update products with categories
try:
    # Get all products without categories
    products = db.query(DimProduct).filter(DimProduct.category == None).all()
    
    print(f"Found {len(products)} products without categories")
    
    # Update each product with a category
    updated = 0
    for product in products:
        product.category = get_category(product.product_name)
        updated += 1
        if updated % 100 == 0:
            print(f"  Updated {updated} products...")
    
    db.commit()
    print(f"✓ Successfully updated {updated} products with categories")
    
    # Show distribution
    categories = db.query(DimProduct.category, func.count('*')).group_by(DimProduct.category).all()
    print("\nCategory Distribution:")
    for cat, count in categories:
        print(f"  {cat}: {count} products")
        
except Exception as e:
    print(f"✗ Error: {e}")
    db.rollback()
finally:
    db.close()

