from fastapi import APIRouter, File, UploadFile, HTTPException, Depends
import shutil
import os
from typing import Optional
from app.services.etl_service import etl_service
from app.services.warehouse_service import warehouse_service
from app.core.config import settings
from app.schemas.analytics_schema import UploadMetadata, StandardScalerResponse, DatasetLoadResponse
from app.core.database import get_db
from sqlalchemy.orm import Session

router = APIRouter(prefix="/upload", tags=["Upload"])

@router.post("", response_model=UploadMetadata)
async def upload_file(file: UploadFile = File(...)):
    if not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only CSV files allowed")   

    file_base_dir = settings.UPLOAD_DIR
    os.makedirs(file_base_dir, exist_ok=True)
    file_path = os.path.join(file_base_dir, file.filename)
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Run ETL check/preview
    df = etl_service.process_csv(file_path)

    return {
        "filename": file.filename,
        "row_count": len(df),
        "columns": df.columns.tolist()
    }

@router.post("/dataset", response_model=DatasetLoadResponse)
async def upload_dataset(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    """Accept CSV, run dynamic ETL, standardize, and load into the fixed Star Schema."""
    if not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only CSV files allowed")

    file_base_dir = settings.UPLOAD_DIR
    os.makedirs(file_base_dir, exist_ok=True)
    file_path = os.path.join(file_base_dir, file.filename)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    df_standard, mapping = etl_service.process_dataset(file_path)

    if df_standard.empty:
        raise HTTPException(status_code=400, detail="No valid rows after cleaning; dataset may be empty or invalid")

    warehouse_service.load_standard_dataframe(db, df_standard)

    return {
        "message": "Data loaded successfully",
        "rows_processed": int(len(df_standard)),
        "mapping": mapping,
    }


@router.post("/dataset/standardize", response_model=StandardScalerResponse)
async def upload_and_standardize(
    file: UploadFile = File(...),
    manual_mapping: Optional[str] = None,
):
    """Standardize dataset only (no DB load)."""
    if not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only CSV files allowed")

    temp_dir = os.path.join(settings.UPLOAD_DIR, "temp")
    os.makedirs(temp_dir, exist_ok=True)
    temp_path = os.path.join(temp_dir, file.filename)

    with open(temp_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    mapping_dict = None
    if manual_mapping:
        import json

        try:
            mapping_dict = json.loads(manual_mapping)
        except Exception:
            mapping_dict = None

    results = etl_service.process_dynamic_dataset(temp_path, mapping_dict)
    return {
        "message": "Dataset processed and standardized successfully",
        **results,
    }
