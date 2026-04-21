import os
import logging
from typing import Dict, Optional, Tuple

import pandas as pd
from fastapi import HTTPException

logger = logging.getLogger(__name__)


STANDARD_COLUMNS = [
    "transaction_id",
    "product",
    "quantity",
    "price",
    "date",
    "customer",
    "location",
]


class ETLService:
    def load_csv(self, file_path: str) -> pd.DataFrame:
        try:
            return pd.read_csv(file_path, encoding="utf-8")
        except UnicodeDecodeError:
            return pd.read_csv(file_path, encoding="latin1")

    def normalize_columns(self, df: pd.DataFrame) -> pd.DataFrame:
        df = df.copy()
        df.columns = [
            str(c).strip().lower().replace(" ", "_")
            for c in df.columns
        ]
        return df

    def detect_columns(self, df: pd.DataFrame) -> Dict[str, str]:
        """Detect columns dynamically using priority-based keyword matching on normalized columns."""
        # Keywords organized by priority (exact matches first, then broader patterns)
        keywords = {
            "transaction_id": ["order_id", "invoice_id", "transaction_id", "order", "invoice", "transaction", "bill"],
            "product": ["product_name", "item_name", "product_id", "product", "item", "description"],
            "quantity": ["quantity", "qty", "units"],
            "price": ["sales", "unit_price", "price", "amount", "revenue"],
            "date": ["order_date", "purchase_date", "date", "order_time", "time"],
            "customer": ["customer_name", "customer_id", "client_name", "customer", "client", "user"],
            "country": ["country"],
            "city": ["city"],
        }

        mapping: Dict[str, str] = {}
        used_cols = set()
        
        for std_col in ["transaction_id", "product", "quantity", "price", "date", "customer", "country", "city"]:
            kws = keywords.get(std_col, [])
            for kw in kws:  # Try keywords in priority order
                for col in df.columns:
                    if col in used_cols:
                        continue
                    # Exact match first, then substring match
                    if col == kw or kw in col:
                        mapping[std_col] = col
                        used_cols.add(col)
                        break
                if std_col in mapping:
                    break

        # Map location-related fields (country, city) to a combined "location" for backward compatibility
        # But keep country and city separate for warehouse processing
        if "country" in mapping and "city" in mapping:
            # We'll handle this in standardize_data
            pass
        elif "country" in mapping:
            mapping["location"] = mapping.pop("country")
        elif "city" in mapping:
            mapping["location"] = mapping.pop("city")

        return mapping

    def validate_mapping(self, mapping: Dict[str, str]) -> None:
        required = ["transaction_id", "product", "quantity"]
        for field in required:
            if field not in mapping:
                raise HTTPException(status_code=400, detail=f"Missing required field: {field}")
        
        # Also check that we have at least country or location
        has_location = any(k in mapping for k in ["country", "location"])
        if not has_location:
            # It's okay to not have location, just warn
            pass

    def clean_data(self, df: pd.DataFrame, mapping: Dict[str, str]) -> pd.DataFrame:
        """Clean dataframe using ONLY mapping-based column references."""
        df = df.copy()

        subset_cols = []
        for key in ["transaction_id", "product", "quantity"]:
            if key in mapping and mapping[key]:
                subset_cols.append(mapping[key])

        if subset_cols:
            df = df.dropna(subset=subset_cols)

        # Quantity conversion + filter
        qty_col = mapping["quantity"]
        df[qty_col] = pd.to_numeric(df[qty_col], errors="coerce")
        df = df[df[qty_col] > 0]

        # Price conversion (optional)
        if "price" in mapping:
            price_col = mapping["price"]
            df[price_col] = pd.to_numeric(df[price_col], errors="coerce")

        # Date conversion (optional)
        if "date" in mapping:
            date_col = mapping["date"]
            df[date_col] = pd.to_datetime(df[date_col], errors="coerce")
        
        # Country/city are handled in standardize_data, no special cleaning needed

        return df

    def standardize_data(self, df: pd.DataFrame, mapping: Dict[str, str]) -> pd.DataFrame:
        """Convert cleaned df to the fixed internal schema."""
        # Build location string if both country and city are available
        location_value = None
        if "country" in mapping and "city" in mapping:
            country = df[mapping["country"]].astype(str)
            city = df[mapping["city"]].astype(str)
            location_value = country + ", " + city
        elif "location" in mapping:
            location_value = df[mapping["location"]]
        elif "country" in mapping:
            location_value = df[mapping["country"]]
        
        df_standard = pd.DataFrame(
            {
                "transaction_id": df[mapping["transaction_id"]],
                "product": df[mapping["product"]],
                "quantity": df[mapping["quantity"]],
                "price": df[mapping["price"]] if "price" in mapping else 1,
                "date": df[mapping["date"]] if "date" in mapping else None,
                "customer": df[mapping["customer"]] if "customer" in mapping else None,
                "location": location_value if location_value is not None else None,
            }
        )

        # Post-standardization coercions (still no original column names)
        df_standard["quantity"] = pd.to_numeric(df_standard["quantity"], errors="coerce")
        df_standard = df_standard[df_standard["quantity"] > 0]
        df_standard["quantity"] = df_standard["quantity"].astype(int)

        df_standard["price"] = pd.to_numeric(df_standard["price"], errors="coerce").fillna(1.0)
        df_standard["transaction_id"] = df_standard["transaction_id"].astype(str)
        df_standard["product"] = df_standard["product"].astype(str)

        if "date" in df_standard.columns:
            df_standard["date"] = pd.to_datetime(df_standard["date"], errors="coerce")

        return df_standard

    def process_dataset(
        self, file_path: str, manual_mapping: Optional[Dict[str, str]] = None
    ) -> Tuple[pd.DataFrame, Dict[str, str]]:
        df = self.load_csv(file_path)
        df = self.normalize_columns(df)

        mapping = manual_mapping if manual_mapping else self.detect_columns(df)
        self.validate_mapping(mapping)

        df_clean = self.clean_data(df, mapping)
        df_standard = self.standardize_data(df_clean, mapping)

        return df_standard, mapping

    def process_csv(self, file_path: str) -> pd.DataFrame:
        df_standard, _mapping = self.process_dataset(file_path)
        return df_standard

    def process_dynamic_dataset(self, file_path: str, manual_mapping: Optional[Dict[str, str]] = None):
        df_standard, mapping = self.process_dataset(file_path, manual_mapping)

        processed_path = os.path.join("backend/app/data/processed", "standardized.csv")
        os.makedirs(os.path.dirname(processed_path), exist_ok=True)
        df_standard.to_csv(processed_path, index=False)

        return {
            "mapping": mapping,
            "preview": df_standard.head(10).to_dict("records"),
            "row_count": int(len(df_standard)),
        }


etl_service = ETLService()
