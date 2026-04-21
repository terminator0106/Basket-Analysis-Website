from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.services.olap_service import olap_service
from app.schemas.analytics_schema import OlapQueryResult

router = APIRouter(prefix="/olap", tags=["OLAP"])

@router.get("/slice", response_model=List[OlapQueryResult])
def slice_query(year: int, db: Session = Depends(get_db)):
    # Results mapped to schema: month as dimension_value
    results = olap_service.slice_data(db, year)
    return [{"dimension_value": str(r[0]), "total_sales": r[1], "total_quantity": r[2]} for r in results]

@router.get("/dice", response_model=List[OlapQueryResult])
def dice_query(country: str, product: str = None, db: Session = Depends(get_db)):
    results = olap_service.dice_data(db, country, product)
    return [{"dimension_value": r[0], "total_sales": r[1], "total_quantity": r[2]} for r in results]

@router.get("/rollup", response_model=List[OlapQueryResult])
def rollup_query(db: Session = Depends(get_db)):
    results = olap_service.rollup_data(db)
    return [{"dimension_value": str(r[0]), "total_sales": r[1], "total_quantity": r[2]} for r in results]
