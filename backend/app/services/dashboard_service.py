from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.sales import FactSales, DimProduct, DimLocation

class DashboardService:
    @staticmethod
    def get_summary(db: Session):
        total_rev = db.query(func.sum(FactSales.quantity * FactSales.price)).scalar() or 0.0
        total_trans = db.query(func.count(FactSales.sales_id)).scalar() or 0
        active_regions = db.query(func.count(DimLocation.country.distinct())).scalar() or 0

        top_product = (
            db.query(DimProduct.product_name)
            .join(FactSales, FactSales.product_id == DimProduct.product_id)
            .group_by(DimProduct.product_name)
            .order_by(func.sum(FactSales.quantity).desc())
            .first()
        )
        top_product_name = top_product[0] if top_product else "N/A"

        return {
            "total_revenue": total_rev,
            "total_transactions": total_trans,
            "top_selling_product": top_product_name,
            "active_regions": active_regions
        }

dashboard_service = DashboardService()
