from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.services.reports_service import reports_service

router = APIRouter(prefix="/reports", tags=["Reports"])

@router.get("/all")
def get_all_reports(db: Session = Depends(get_db)):
    """Get all available reports"""
    return reports_service.get_all_reports(db)

@router.get("/top-products")
def get_top_products(limit: int = 10, db: Session = Depends(get_db)):
    """Get top products by revenue"""
    return reports_service.get_top_products(db, limit)

@router.get("/top-customers")
def get_top_customers(limit: int = 10, db: Session = Depends(get_db)):
    """Get top customers by spending"""
    return reports_service.get_top_customers(db, limit)

@router.get("/sales-by-location")
def get_sales_by_location(db: Session = Depends(get_db)):
    """Get sales breakdown by location"""
    return reports_service.get_sales_by_location(db)

@router.get("/monthly-trends")
def get_monthly_trends(year: int = 2016, db: Session = Depends(get_db)):
    """Get monthly sales trends"""
    return reports_service.get_monthly_trends(db, year)

@router.get("/category-performance")
def get_category_performance(db: Session = Depends(get_db)):
    """Get category performance metrics"""
    return reports_service.get_category_performance(db)
