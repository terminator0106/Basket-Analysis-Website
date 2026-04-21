from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.services.mining_service import mining_service
from app.schemas.analytics_schema import MiningResult

router = APIRouter(prefix="/mining", tags=["Mining"])

@router.get("/apriori", response_model=MiningResult)
def run_mining(min_support: float = 0.05, db: Session = Depends(get_db)):
    return mining_service.run_apriori(db, min_support)
