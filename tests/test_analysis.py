import pandas as pd
import pytest

import analysis as an


@pytest.fixture
def data():
    orders = pd.DataFrame({
        "order_id": ["o1", "o2", "o3", "o4"],
        "customer_id": ["c1", "c2", "c3", "c1"],
        "order_status": ["delivered", "delivered", "canceled", "delivered"],
        "order_purchase_timestamp": pd.to_datetime(["2017-01-01", "2017-01-02", "2017-01-02", "2017-03-01"]),
        "order_approved_at": pd.to_datetime(["2017-01-01", "2017-01-02", "2017-01-02", "2017-03-01"]),
        "order_delivered_customer_date": pd.to_datetime(["2017-01-05", "2017-01-12", None, "2017-03-03"]),
    })
    items = pd.DataFrame({
        "order_id": ["o1", "o1", "o2", "o3", "o4"],
        "order_item_id": [1, 2, 1, 1, 1],
        "product_id": ["p1", "p2", "p1", "p2", "p3"],
        "price": [10.0, 20.0, 30.0, 100.0, 50.0],
    })
    products = pd.DataFrame({
        "product_id": ["p1", "p2", "p3"],
        "product_category_name": ["beleza_saude", "esporte_lazer", None],
    })
    translation = pd.DataFrame({
        "product_category_name": ["beleza_saude", "esporte_lazer"],
        "product_category_name_english": ["health_beauty", "sports_leisure"],
    })
    customers = pd.DataFrame({
        "customer_id": ["c1", "c2", "c3"],
        "customer_state": ["SP", "SP", "RJ"],
        "customer_zip_code_prefix": [1000, 1000, 2000],
    })
    reviews = pd.DataFrame({
        "order_id": ["o1", "o2"],
        "review_score": [5, 3],
        "review_creation_date": pd.to_datetime(["2017-01-06", "2017-01-13"]),
    })
    payments = pd.DataFrame({
        "order_id": ["o1", "o2", "o3"],
        "payment_type": ["credit_card", "boleto", "credit_card"],
        "payment_value": [30.0, 30.0, 100.0],
    })
    geo = pd.DataFrame({
        "geolocation_zip_code_prefix": [1000, 2000],
        "geolocation_lat": [-23.5, -22.9],
        "geolocation_lng": [-46.6, -43.2],
    })
    return dict(orders=orders, items=items, products=products, translation=translation,
                customers=customers, reviews=reviews, payments=payments, geo=geo)


JAN = ("2017-01-01", "2017-01-31")


def test_end_date_is_included(data):
    assert len(an.orders_in_range(data["orders"], "2017-01-01", "2017-01-02")) == 3


def test_sales_summary(data):
    revenue, sold = an.sales_summary(data["orders"], data["items"], *JAN)
    assert revenue == 160.0
    assert sold == 4


def test_average_delivery_days_skips_undelivered(data):
    assert an.average_delivery_days(data["orders"], *JAN) == 7.0  # (4 + 10) / 2


def test_average_delivery_days_empty_range(data):
    assert an.average_delivery_days(data["orders"], "2018-01-01", "2018-01-31") is None


def test_daily_revenue_leaves_out_canceled(data):
    daily = an.daily_revenue(data["orders"], data["items"], *JAN)
    assert daily["revenue"].tolist() == [30.0, 30.0]


def test_payment_summary(data):
    pay = an.payment_summary(data["orders"], data["payments"], *JAN)
    assert pay.iloc[0].to_dict() == {"payment_type": "credit_card", "total_value": 130.0, "times_used": 2}


def test_category_revenue_uses_english_names(data):
    cats = an.category_revenue(data["orders"], data["items"], data["products"], data["translation"],
                               "2017-01-01", "2017-03-31")
    assert cats["category"].tolist() == ["sports_leisure", "unknown", "health_beauty"]


def test_top_category_per_state(data):
    best = an.top_category_per_state(data["orders"], data["items"], data["products"],
                                     data["translation"], data["customers"], *JAN)
    assert dict(zip(best["customer_state"], best["category"])) == {"SP": "health_beauty", "RJ": "sports_leisure"}


def test_review_score_by_category(data):
    r = an.review_score_by_category(data["reviews"], data["items"], data["products"], data["translation"], *JAN)
    assert dict(zip(r["category"], r["avg_score"])) == {"health_beauty": 4.0, "sports_leisure": 5.0}


def test_customer_locations(data):
    pts = an.customer_locations(data["orders"], data["customers"], data["geo"], *JAN)
    assert list(pts.columns) == ["lat", "lon"]
    assert len(pts) == 3
