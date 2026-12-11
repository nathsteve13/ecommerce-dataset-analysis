"""Calculations behind the dashboard. Plain pandas, so they can be tested without Streamlit."""
import pandas as pd


def in_range(df: pd.DataFrame, col: str, start, end) -> pd.DataFrame:
    """Rows where df[col] falls between start and end (both days included)."""
    start = pd.Timestamp(start)
    end = pd.Timestamp(end) + pd.Timedelta(days=1)
    return df[(df[col] >= start) & (df[col] < end)]


def orders_in_range(orders, start, end):
    return in_range(orders, "order_purchase_timestamp", start, end)


def average_delivery_days(orders, start, end):
    """Average days from purchase to delivery, or None if nothing was delivered."""
    o = orders_in_range(orders, start, end).dropna(subset=["order_delivered_customer_date"])
    if o.empty:
        return None
    days = (o["order_delivered_customer_date"] - o["order_purchase_timestamp"]).dt.days
    return float(days.mean())


def sales_summary(orders, order_items, start, end):
    """Total revenue and number of items sold in the date range."""
    ids = orders_in_range(orders, start, end)["order_id"]
    items = order_items[order_items["order_id"].isin(ids)]
    return float(items["price"].sum()), int(len(items))


def average_review_score(reviews, start, end):
    r = in_range(reviews, "review_creation_date", start, end)
    return None if r.empty else float(r["review_score"].mean())


def daily_revenue(orders, order_items, start, end):
    """Revenue per day by approval date, cancelled orders left out."""
    o = orders[orders["order_status"] != "canceled"]
    o = in_range(o, "order_approved_at", start, end)
    merged = o[["order_id", "order_approved_at"]].merge(order_items[["order_id", "price"]], on="order_id")
    return (
        merged.groupby(merged["order_approved_at"].dt.date)["price"].sum()
        .rename_axis("date").reset_index(name="revenue")
    )


def payment_summary(orders, payments, start, end):
    """Total value and number of uses per payment type."""
    ids = orders_in_range(orders, start, end)["order_id"]
    p = payments[payments["order_id"].isin(ids)]
    return (
        p.groupby("payment_type")
        .agg(total_value=("payment_value", "sum"), times_used=("order_id", "count"))
        .sort_values("total_value", ascending=False)
        .reset_index()
    )


def add_english_category(products, translation):
    """Add an English category name column, falling back to the Portuguese name."""
    p = products.merge(translation, on="product_category_name", how="left")
    p["category"] = (
        p["product_category_name_english"]
        .fillna(p["product_category_name"])
        .fillna("unknown")
    )
    return p[["product_id", "category"]]


def category_revenue(orders, order_items, products, translation, start, end):
    """Revenue and items sold per category, highest revenue first."""
    ids = orders_in_range(orders, start, end)["order_id"]
    items = order_items[order_items["order_id"].isin(ids)]
    items = items.merge(add_english_category(products, translation), on="product_id")
    return (
        items.groupby("category")
        .agg(revenue=("price", "sum"), items_sold=("order_item_id", "count"))
        .sort_values("revenue", ascending=False)
        .reset_index()
    )


def top_category_per_state(orders, order_items, products, translation, customers, start, end):
    """Best-selling category in each customer state."""
    o = orders_in_range(orders, start, end)[["order_id", "customer_id"]]
    df = (
        order_items[["order_id", "product_id"]]
        .merge(o, on="order_id")
        .merge(customers[["customer_id", "customer_state"]], on="customer_id")
        .merge(add_english_category(products, translation), on="product_id")
    )
    counts = df.groupby(["customer_state", "category"]).size().reset_index(name="items_sold")
    if counts.empty:
        return counts
    best = counts.loc[counts.groupby("customer_state")["items_sold"].idxmax()]
    return best.sort_values("items_sold", ascending=False).reset_index(drop=True)


def review_score_by_category(reviews, order_items, products, translation, start, end):
    """Average review score per category, lowest first."""
    r = in_range(reviews, "review_creation_date", start, end)[["order_id", "review_score"]]
    df = (
        order_items[["order_id", "product_id"]].drop_duplicates()
        .merge(r, on="order_id")
        .merge(add_english_category(products, translation), on="product_id")
    )
    return (
        df.groupby("category")["review_score"].mean()
        .sort_values().reset_index(name="avg_score")
    )


def customer_locations(orders, customers, geolocation, start, end):
    """One map point (lat, lon) per order, based on the customer's zip code."""
    o = orders_in_range(orders, start, end)[["order_id", "customer_id"]]
    df = (
        o.merge(customers[["customer_id", "customer_zip_code_prefix"]], on="customer_id")
        .merge(geolocation, left_on="customer_zip_code_prefix", right_on="geolocation_zip_code_prefix")
    )
    return df.rename(columns={"geolocation_lat": "lat", "geolocation_lng": "lon"})[["lat", "lon"]]
