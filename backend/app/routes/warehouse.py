from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.core.database import get_db, engine
from app.models.sales import Base, FactSales, DimProduct, DimCustomer, DimTime, DimLocation
from app.services.warehouse_service import warehouse_service
from app.services.etl_service import etl_service
from app.core.config import settings
from app.schemas.analytics_schema import WarehouseBuildResponse
import os
import shutil
import logging

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/warehouse", tags=["Warehouse"])

@router.get("/status")
def get_warehouse_status(db: Session = Depends(get_db)):
    """Returns the name of the currently uploaded and processed file."""
    try:
        fact_count = db.query(FactSales).count()
        status_file = os.path.join(settings.UPLOAD_DIR, "current_dataset.txt")
        filename = None
        if os.path.exists(status_file):
            with open(status_file, "r") as f:
                filename = f.read().strip()

        return {
            "is_populated": fact_count > 0,
            "filename": filename if fact_count > 0 else None,
            "row_count": fact_count
        }
    except Exception as e:
        logger.error(f"Status check failed: {str(e)}")
        return {"is_populated": False, "filename": None, "row_count": 0}

@router.post("/build")
def build_warehouse(filename: str = Query(...), db: Session = Depends(get_db)):
    file_path = os.path.join(settings.UPLOAD_DIR, filename)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail=f"File not found at {file_path}")

    try:
        # 1. Clear existing data with raw SQL for speed and reliability
        db.execute(text("SET FOREIGN_KEY_CHECKS = 0;"))
        db.execute(text(f"TRUNCATE TABLE {FactSales.__tablename__};"))
        db.execute(text(f"TRUNCATE TABLE {DimProduct.__tablename__};"))
        db.execute(text(f"TRUNCATE TABLE {DimCustomer.__tablename__};"))
        db.execute(text(f"TRUNCATE TABLE {DimTime.__tablename__};"))
        db.execute(text(f"TRUNCATE TABLE {DimLocation.__tablename__};"))
        db.execute(text("SET FOREIGN_KEY_CHECKS = 1;"))
        db.commit()

        # 2. Process and Load
        df = etl_service.process_csv(file_path)
        if df.empty:
            raise ValueError("The processed dataset is empty. Check CSV format.")
            
        stats = warehouse_service.load_standard_dataframe(db, df)

        # 3. Mark as current
        status_file = os.path.join(settings.UPLOAD_DIR, "current_dataset.txt")
        with open(status_file, "w") as f:
            f.write(filename)

        return {
            "status": "success",
            "message": "Data warehouse populated successfully with Star Schema",
            "details": stats
        }
    except Exception as e:
        db.rollback()
        logger.exception("ETL Build Failed")
        raise HTTPException(status_code=500, detail=f"ETL Error: {str(e)}")

@router.delete("/reset")
def reset_warehouse(db: Session = Depends(get_db)):
    """Deletes all data from the warehouse and removes the current file record."""
    try:
        db.execute(text("SET FOREIGN_KEY_CHECKS = 0;"))
        db.execute(text(f"TRUNCATE TABLE {FactSales.__tablename__};"))
        db.execute(text(f"TRUNCATE TABLE {DimProduct.__tablename__};"))
        db.execute(text(f"TRUNCATE TABLE {DimCustomer.__tablename__};"))
        db.execute(text(f"TRUNCATE TABLE {DimTime.__tablename__};"))
        db.execute(text(f"TRUNCATE TABLE {DimLocation.__tablename__};"))
        db.execute(text("SET FOREIGN_KEY_CHECKS = 1;"))
        db.commit()

        status_file = os.path.join(settings.UPLOAD_DIR, "current_dataset.txt")
        if os.path.exists(status_file):
            os.remove(status_file)

        return {"message": "Warehouse reset successfully"}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
