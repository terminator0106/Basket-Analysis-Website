from sqlalchemy.orm import Session
from sqlalchemy import func, text
from app.models.sales import FactSales, DimProduct, DimCustomer, DimLocation, DimTime
import logging

logger = logging.getLogger(__name__)

class ReportsService:
    
    @staticmethod
    def get_top_products(db: Session, limit: int = 10):
        """Get top products by revenue"""
        try:
            results = db.query(
                DimProduct.product_name,
                DimProduct.category,
                func.sum(FactSales.quantity).label('total_quantity'),
                func.sum(FactSales.quantity * FactSales.price).label('total_revenue'),
                func.count(FactSales.sales_id).label('transaction_count')
            ).join(FactSales, FactSales.product_id == DimProduct.product_id) \
             .group_by(DimProduct.product_id, DimProduct.product_name, DimProduct.category) \
             .order_by(func.sum(FactSales.quantity * FactSales.price).desc()) \
             .limit(limit).all()
            
            return [
                {
                    'product_name': r[0],
                    'category': r[1],
                    'quantity': int(r[2]),
                    'revenue': float(r[3]),
                    'transactions': int(r[4])
                }
                for r in results
            ]
        except Exception as e:
            logger.error(f"Error getting top products: {str(e)}")
            return []
    
    @staticmethod
    def get_top_customers(db: Session, limit: int = 10):
        """Get top customers by spending"""
        try:
            results = db.query(
                DimCustomer.customer_name,
                func.sum(FactSales.quantity * FactSales.price).label('total_spent'),
                func.count(FactSales.sales_id).label('purchase_count'),
                func.sum(FactSales.quantity).label('items_purchased')
            ).join(FactSales, FactSales.customer_id == DimCustomer.customer_id) \
             .group_by(DimCustomer.customer_id, DimCustomer.customer_name) \
             .order_by(func.sum(FactSales.quantity * FactSales.price).desc()) \
             .limit(limit).all()
            
            return [
                {
                    'customer_name': r[0],
                    'total_spent': float(r[1]),
                    'purchases': int(r[2]),
                    'items_purchased': int(r[3])
                }
                for r in results
            ]
        except Exception as e:
            logger.error(f"Error getting top customers: {str(e)}")
            return []
    
    @staticmethod
    def get_sales_by_location(db: Session):
        """Get sales breakdown by location"""
        try:
            results = db.query(
                DimLocation.country,
                DimLocation.city,
                func.sum(FactSales.quantity * FactSales.price).label('total_revenue'),
                func.sum(FactSales.quantity).label('total_quantity'),
                func.count(FactSales.sales_id).label('transactions')
            ).join(FactSales, FactSales.location_id == DimLocation.location_id) \
             .group_by(DimLocation.location_id, DimLocation.country, DimLocation.city) \
             .order_by(func.sum(FactSales.quantity * FactSales.price).desc()) \
             .all()
            
            return [
                {
                    'country': r[0],
                    'city': r[1],
                    'revenue': float(r[2]),
                    'quantity': int(r[3]),
                    'transactions': int(r[4])
                }
                for r in results
            ]
        except Exception as e:
            logger.error(f"Error getting sales by location: {str(e)}")
            return []
    
    @staticmethod
    def get_monthly_trends(db: Session, year: int = 2016):
        """Get monthly sales trends for a given year"""
        try:
            results = db.query(
                DimTime.month,
                func.sum(FactSales.quantity * FactSales.price).label('revenue'),
                func.sum(FactSales.quantity).label('quantity'),
                func.count(FactSales.sales_id).label('transactions')
            ).join(FactSales, FactSales.time_id == DimTime.time_id) \
             .filter(DimTime.year == year) \
             .group_by(DimTime.month) \
             .order_by(DimTime.month).all()
            
            month_names = ['', 'January', 'February', 'March', 'April', 'May', 'June',
                          'July', 'August', 'September', 'October', 'November', 'December']
            
            return [
                {
                    'month': month_names[r[0]] if r[0] < len(month_names) else f'Month {r[0]}',
                    'revenue': float(r[1]),
                    'quantity': int(r[2]),
                    'transactions': int(r[3])
                }
                for r in results
            ]
        except Exception as e:
            logger.error(f"Error getting monthly trends: {str(e)}")
            return []
    
    @staticmethod
    def get_category_performance(db: Session):
        """Get sales performance by product category"""
        try:
            results = db.query(
                DimProduct.category,
                func.count(FactSales.sales_id).label('transactions'),
                func.sum(FactSales.quantity).label('total_quantity'),
                func.sum(FactSales.quantity * FactSales.price).label('total_revenue'),
                func.avg(FactSales.price).label('avg_price')
            ).join(FactSales, FactSales.product_id == DimProduct.product_id) \
             .group_by(DimProduct.category) \
             .order_by(func.sum(FactSales.quantity * FactSales.price).desc()) \
             .all()
            
            return [
                {
                    'category': r[0],
                    'transactions': int(r[1]),
                    'quantity': int(r[2]),
                    'revenue': float(r[3]),
                    'avg_price': float(r[4])
                }
                for r in results
            ]
        except Exception as e:
            logger.error(f"Error getting category performance: {str(e)}")
            return []
    
    @staticmethod
    def get_all_reports(db: Session):
        """Get all reports at once"""
        return {
            'top_products': ReportsService.get_top_products(db, limit=15),
            'top_customers': ReportsService.get_top_customers(db, limit=15),
            'sales_by_location': ReportsService.get_sales_by_location(db),
            'monthly_trends': ReportsService.get_monthly_trends(db, year=2016),
            'category_performance': ReportsService.get_category_performance(db)
        }

# Singleton instance
reports_service = ReportsService()
