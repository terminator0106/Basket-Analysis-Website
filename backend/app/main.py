from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.database import engine, Base
from app.routes import upload, warehouse, dashboard, olap, mining, reports
import os
from app.core.config import settings

# Create database tables
# In production, use Alembic, but for now Base.metadata.create_all is fine
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Retail Data Warehouse API")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ensure upload directory exists
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)

# Include Routers
app.include_router(upload.router)
app.include_router(warehouse.router)
app.include_router(dashboard.router)
app.include_router(olap.router)
app.include_router(mining.router)
app.include_router(reports.router)

@app.get("/")
def read_root():
    return {"message": "Welcome to the Retail Data Warehouse API"}
