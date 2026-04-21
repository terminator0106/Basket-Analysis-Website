import pandas as pd
from mlxtend.frequent_patterns import apriori, association_rules
from sqlalchemy.orm import Session
from app.models.sales import FactSales, DimProduct
import logging

logger = logging.getLogger(__name__)

class MiningService:
    @staticmethod
    def run_apriori(db: Session, min_support: float = 0.001):
        """
        Run Apriori algorithm for market basket analysis.
        min_support: Minimum support threshold (default 0.001 = 0.1% of transactions)
        For sparse datasets like retail, lower support works better.
        """
        try:
            # Ensure minimum support is reasonable for sparse data
            if min_support > 0.01:
                min_support = 0.01  # Cap at 1% to avoid empty results
            
            # 1. Fetch data from Fact and ProductDim (only top transactions for performance)
            query = db.query(
                FactSales.transaction_id,
                DimProduct.product_name
            ).join(DimProduct, FactSales.product_id == DimProduct.product_id).filter(
                DimProduct.product_name != None
            ).order_by(FactSales.transaction_id)

            # Get data
            data = query.all()
            if not data:
                return {"frequent_itemsets": [], "rules": [], "stats": {"total_transactions": 0}}

            df = pd.DataFrame(data, columns=['TransactionID', 'Description'])
            
            # Get unique transaction count for reference
            unique_transactions = df['TransactionID'].nunique()
            
            # 2. Pivot to Basket format (binary matrix)
            # Group by transaction, get list of products per transaction
            basket_dict = {}
            for trans_id, group_df in df.groupby('TransactionID'):
                products = set(group_df['Description'].unique())
                basket_dict[trans_id] = products
            
            # Convert to one-hot encoded dataframe
            all_products = set(df['Description'].unique())
            basket_data = []
            for trans_id in sorted(basket_dict.keys()):
                row = {product: (1 if product in basket_dict[trans_id] else 0) 
                       for product in all_products}
                basket_data.append(row)
            
            basket_sets = pd.DataFrame(basket_data)
            
            if basket_sets.empty:
                return {"frequent_itemsets": [], "rules": [], "stats": {"total_transactions": 0}}
            
            # 3. Run Apriori
            frequent_itemsets = apriori(
                basket_sets, 
                min_support=min_support, 
                use_colnames=True,
                max_len=4  # Allow up to 4-item sets for better rules
            )

            if frequent_itemsets.empty:
                # If no results, try with lower support
                if min_support > 0.0001:
                    return MiningService.run_apriori(db, min_support / 2)
                else:
                    return {
                        "frequent_itemsets": [], 
                        "rules": [], 
                        "stats": {
                            "total_transactions": unique_transactions,
                            "total_products": len(all_products),
                            "message": "No frequent itemsets found at this support level"
                        }
                    }

            # 4. Generate rules - use co-occurrence approach for sparse data
            rules_list = []
            multi_item_itemsets = frequent_itemsets[frequent_itemsets['itemsets'].apply(lambda x: len(x) > 1)]
            
            if len(multi_item_itemsets) > 0:
                # Try traditional association rules first
                try:
                    rules = association_rules(
                        frequent_itemsets, 
                        metric="lift", 
                        min_threshold=0.5,
                        num_itemsets=len(frequent_itemsets)
                    )
                    if not rules.empty:
                        rules = rules.sort_values('lift', ascending=False)
                        rules_list = rules.to_dict('records')
                except:
                    pass
            
            # If still no rules, find co-occurrences manually
            if len(rules_list) == 0:
                co_pairs = {}
                
                # Count co-occurrences in transactions
                for trans_id, products in basket_dict.items():
                    if len(products) >= 2:
                        products_list = sorted(list(products))
                        for i in range(len(products_list)):
                            for j in range(i + 1, len(products_list)):
                                pair = (products_list[i], products_list[j])
                                co_pairs[pair] = co_pairs.get(pair, 0) + 1
                
                # Filter pairs with at least 2 co-occurrences
                min_co_count = 2
                
                for (item1, item2), count in sorted(
                    co_pairs.items(), key=lambda x: x[1], reverse=True
                ):
                    if count >= min_co_count:
                        # Get support for individual items
                        item1_count = sum(
                            1 for products in basket_dict.values() 
                            if item1 in products
                        )
                        item2_count = sum(
                            1 for products in basket_dict.values() 
                            if item2 in products
                        )
                        
                        item1_support = item1_count / unique_transactions
                        item2_support = item2_count / unique_transactions
                        co_support = count / unique_transactions
                        
                        # Calculate lift
                        confidence = co_support / item1_support if item1_support > 0 else 0
                        lift = confidence / item2_support if item2_support > 0 else 0
                        
                        rules_list.append({
                            'antecedents': [item1],
                            'consequents': [item2],
                            'support': float(co_support),
                            'confidence': float(confidence),
                            'lift': float(lift)
                        })
                
                # Sort by lift and limit to top 100
                rules_list = sorted(
                    rules_list, key=lambda x: x['lift'], reverse=True
                )[:100]

            # 5. Format for JSON
            frequent_itemsets['itemsets'] = frequent_itemsets['itemsets'].apply(lambda x: sorted(list(x)))

            return {
                "frequent_itemsets": frequent_itemsets.head(50).to_dict('records'),
                "rules": rules_list[:50],
                "stats": {
                    "total_transactions": unique_transactions,
                    "total_products": len(all_products),
                    "min_support_used": min_support,
                    "itemsets_count": len(frequent_itemsets),
                    "rules_count": len(rules_list)
                }
            }
        except Exception as e:
            logger.error(f"Apriori Error: {str(e)}")
            return {
                "frequent_itemsets": [], 
                "rules": [], 
                "error": str(e),
                "stats": {}
            }
            logger.error(f"Apriori Error: {str(e)}")
            return {"frequent_itemsets": [], "rules": [], "error": str(e)}

mining_service = MiningService()
