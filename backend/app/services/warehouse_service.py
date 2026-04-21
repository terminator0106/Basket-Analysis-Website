import logging
from datetime import date as date_type
from typing import Dict, Optional, Tuple

import pandas as pd
from sqlalchemy.orm import Session

from app.models.sales import DimProduct, DimCustomer, DimTime, DimLocation, FactSales

logger = logging.getLogger(__name__)


class WarehouseService:
    def insert_dim_product(self, db: Session, product_name: str, category: Optional[str] = None) -> int:
        existing = (
            db.query(DimProduct)
            .filter(DimProduct.product_name == product_name)
            .first()
        )
        if existing:
            return int(existing.product_id)

        obj = DimProduct(product_name=product_name, category=category)
        db.add(obj)
        db.flush()
        return int(obj.product_id)

    def insert_dim_customer(self, db: Session, customer_name: str) -> int:
        existing = (
            db.query(DimCustomer)
            .filter(DimCustomer.customer_name == customer_name)
            .first()
        )
        if existing:
            return int(existing.customer_id)

        obj = DimCustomer(customer_name=customer_name)
        db.add(obj)
        db.flush()
        return int(obj.customer_id)

    def insert_dim_time(self, db: Session, dt: date_type) -> int:
        existing = db.query(DimTime).filter(DimTime.date == dt).first()
        if existing:
            return int(existing.time_id)

        obj = DimTime(date=dt, month=int(dt.month), year=int(dt.year))
        db.add(obj)
        db.flush()
        return int(obj.time_id)

    def insert_dim_location(self, db: Session, country: str, city: Optional[str] = None) -> int:
        q = db.query(DimLocation).filter(DimLocation.country == country)
        if city is None:
            q = q.filter(DimLocation.city.is_(None))
        else:
            q = q.filter(DimLocation.city == city)
        existing = q.first()
        if existing:
            return int(existing.location_id)

        obj = DimLocation(country=country, city=city)
        db.add(obj)
        db.flush()
        return int(obj.location_id)

    def load_standard_dataframe(self, db: Session, df_standard: pd.DataFrame) -> Dict[str, int]:
        """Load the standardized internal format into the fixed Star Schema."""
        required_cols = {"transaction_id", "product", "quantity"}
        if not required_cols.issubset(df_standard.columns):
            missing = sorted(required_cols - set(df_standard.columns))
            raise ValueError(f"Standard dataframe missing required columns: {missing}")

        product_cache: Dict[str, int] = {}
        customer_cache: Dict[str, int] = {}
        time_cache: Dict[date_type, int] = {}
        location_cache: Dict[Tuple[str, Optional[str]], int] = {}

        fact_objects = []

        for row in df_standard.itertuples(index=False):
            transaction_id = str(getattr(row, "transaction_id"))
            product_name = str(getattr(row, "product"))
            quantity = int(getattr(row, "quantity"))
            price = float(getattr(row, "price", 1.0) if getattr(row, "price", None) is not None else 1.0)

            customer_val = getattr(row, "customer", None)
            customer_name = str(customer_val) if customer_val not in (None, "", "nan") else "Unknown"

            location_val = getattr(row, "location", None)
            country = "Unknown"
            city = None
            
            if location_val not in (None, "", "nan"):
                location_str = str(location_val).strip()
                # Check if location contains both country and city (format: "Country, City")
                if "," in location_str:
                    parts = location_str.split(",", 1)
                    country = parts[0].strip()
                    city = parts[1].strip() if len(parts) > 1 else None
                else:
                    country = location_str

            dt_val = getattr(row, "date", None)
            if pd.isna(dt_val) or dt_val is None:
                # If date missing, store a default sentinel date
                dt = date_type(1970, 1, 1)
            else:
                dt = pd.to_datetime(dt_val).date()

            if product_name not in product_cache:
                product_cache[product_name] = self.insert_dim_product(db, product_name)
            if customer_name not in customer_cache:
                customer_cache[customer_name] = self.insert_dim_customer(db, customer_name)
            if dt not in time_cache:
                time_cache[dt] = self.insert_dim_time(db, dt)
            loc_key = (country, city)
            if loc_key not in location_cache:
                location_cache[loc_key] = self.insert_dim_location(db, country=country, city=city)

            fact_objects.append(
                FactSales(
                    transaction_id=transaction_id,
                    product_id=product_cache[product_name],
                    customer_id=customer_cache[customer_name],
                    time_id=time_cache[dt],
                    location_id=location_cache[loc_key],
                    quantity=quantity,
                    price=price,
                )
            )

        chunk_size = 5000
        for i in range(0, len(fact_objects), chunk_size):
            db.bulk_save_objects(fact_objects[i : i + chunk_size])
            db.commit()

        return {
            "products_count": db.query(DimProduct).count(),
            "customers_count": db.query(DimCustomer).count(),
            "time_entries_count": db.query(DimTime).count(),
            "locations_count": db.query(DimLocation).count(),
            "facts_count": db.query(FactSales).count(),
        }


warehouse_service = WarehouseService()
