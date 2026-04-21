from pydantic import BaseModel
from typing import List, Optional

class UploadMetadata(BaseModel):
    filename: str
    row_count: int
    columns: List[str]

class StandardScalerResponse(BaseModel):
    message: str
    mapping: dict
    preview: List[dict]
    row_count: int

class DatasetLoadResponse(BaseModel):
    message: str
    rows_processed: int
    mapping: dict

class DimensionStats(BaseModel):
    products_count: int
    customers_count: int
    time_entries_count: int
    locations_count: int
    facts_count: int

class WarehouseBuildResponse(BaseModel):
    status: str
    message: str
    details: DimensionStats

class OlapQueryResult(BaseModel):
    dimension_value: str
    total_sales: float
    total_quantity: int

class MiningResult(BaseModel):
    frequent_itemsets: List[dict]
    rules: List[dict]
    stats: dict = {}

class DashboardSummary(BaseModel):
    total_revenue: float
    total_transactions: int
    top_selling_product: str
    active_regions: int
