# Retail Data Warehouse Backend (FastAPI)

Production-ready backend for Retail Analytics with Star Schema and Data Mining.

## Tech Stack
- **FastAPI**: Main API framework
- **MySQL**: Data warehouse storage (SQLAlchemy ORM)
- **Pandas/NumPy**: ETL operations
- **Mlxtend**: Apriori algorithm for Market Basket Analysis
- **Uvicorn**: ASGI Server

## Installation
1. Navigate to backend: `cd backend`
2. Install Python 3.10+ dependencies: `pip install -r requirements.txt`
3. Configure `app/core/config.py` with your MySQL credentials.
4. Run server: `uvicorn app.main:app --reload`

## API Endpoints
- `POST /auth/signup`: Create user account
- `POST /auth/login`: Get JWT token
- `POST /upload`: Upload retail CSV
- `POST /warehouse/build`: Build Star Schema and populate Fact/Dim tables
- `GET /olap/slice`: Filter data by year
- `GET /olap/dice`: Multi-dimension filtering
- `GET /mining/apriori`: Run association rule mining
- `GET /dashboard/summary`: High-level metrics for frontend charts

## Schema
- **Fact Table**: Sales (product_id, customer_id, time_id, quantity, total_price)
- **Dimensions**: Product, Customer, Time
