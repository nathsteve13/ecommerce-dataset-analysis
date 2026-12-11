"""Load the Olist CSV files from the data/ folder."""
from pathlib import Path

import pandas as pd
import streamlit as st

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

DATE_COLUMNS = {
    "orders": [
        "order_purchase_timestamp", "order_approved_at",
        "order_delivered_carrier_date", "order_delivered_customer_date",
        "order_estimated_delivery_date",
    ],
    "order_reviews": ["review_creation_date", "review_answer_timestamp"],
}


def read(name: str) -> pd.DataFrame:
    df = pd.read_csv(DATA_DIR / f"{name}_dataset.csv")
    for col in DATE_COLUMNS.get(name, []):
        df[col] = pd.to_datetime(df[col], errors="coerce")
    return df


@st.cache_data(show_spinner="Loading data...")
def load_data() -> dict:
    data = {name: read(name) for name in [
        "customers", "orders", "order_items", "order_payments",
        "order_reviews", "products", "sellers",
    ]}
    data["category_translation"] = pd.read_csv(DATA_DIR / "product_category_name_translation.csv")

    # the geolocation file has ~1M rows with many repeats per zip code,
    # so keep one average point per zip code prefix
    geo = pd.read_csv(DATA_DIR / "geolocation_dataset.csv")
    data["geolocation"] = (
        geo.groupby("geolocation_zip_code_prefix", as_index=False)[["geolocation_lat", "geolocation_lng"]].mean()
    )
    return data
