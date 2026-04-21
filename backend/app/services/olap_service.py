from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.sales import FactSales, DimProduct, DimTime, DimLocation

class OlapService:
    @staticmethod
    def slice_data(db: Session, year: int):
        # Sales by month for a specific year
        return db.query(
            DimTime.month.label("dimension_value"),
            func.sum(FactSales.quantity * FactSales.price).label("total_sales"),
            func.sum(FactSales.quantity).label("total_quantity"),
        ).join(DimTime, FactSales.time_id == DimTime.time_id).filter(DimTime.year == year).group_by(DimTime.month).order_by(DimTime.month).all()

    @staticmethod
    def dice_data(db: Session, country: str, product_name: str = None):
        # Sales by product for a specific country (and optional product filter)
        query = db.query(
            DimProduct.product_name.label("dimension_value"),
            func.sum(FactSales.quantity * FactSales.price).label("total_sales"),
            func.sum(FactSales.quantity).label("total_quantity"),
        ).join(FactSales, FactSales.product_id == DimProduct.product_id).join(DimLocation, FactSales.location_id == DimLocation.location_id).filter(DimLocation.country == country)
        
        if product_name:
            query = query.filter(DimProduct.product_name.like(f"%{product_name}%"))
            
        return query.group_by(DimProduct.product_name).order_by(func.sum(FactSales.quantity * FactSales.price).desc()).limit(10).all()

    @staticmethod
    def rollup_data(db: Session):
        # Yearly sales summary
        return db.query(
            DimTime.year.label("dimension_value"),
            func.sum(FactSales.quantity * FactSales.price).label("total_sales"),
            func.sum(FactSales.quantity).label("total_quantity"),
        ).join(DimTime, FactSales.time_id == DimTime.time_id).group_by(DimTime.year).order_by(DimTime.year).all()

    @staticmethod
    def drilldown_data(db: Session, country: str):
        # Country -> City drilldown
        return db.query(
            DimLocation.city.label("dimension_value"),
            func.sum(FactSales.quantity * FactSales.price).label("total_sales"),
            func.sum(FactSales.quantity).label("total_quantity"),
        ).join(FactSales, FactSales.location_id == DimLocation.location_id).filter(DimLocation.country == country).group_by(DimLocation.city).all()

olap_service = OlapService()
