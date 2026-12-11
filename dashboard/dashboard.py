"""E-commerce dashboard for the Olist Brazilian dataset. Run: streamlit run dashboard/dashboard.py"""
from datetime import date

import matplotlib.pyplot as plt
import streamlit as st

import analysis as an
from data import load_data

st.set_page_config(page_title="Brazil E-Commerce Dashboard", layout="wide")

d = load_data()
orders, items = d["orders"], d["order_items"]
products, translation = d["products"], d["category_translation"]

# sidebar
with st.sidebar:
    st.header("Filter")
    first = orders["order_purchase_timestamp"].min().date()
    last = orders["order_purchase_timestamp"].max().date()
    picked = st.date_input("Date range", value=(date(2017, 1, 1), date(2017, 12, 31)),
                           min_value=first, max_value=last)
    st.caption("Data: Olist Brazilian E-Commerce (2016-2018)")

if len(picked) != 2:
    st.info("Pick an end date.")
    st.stop()
start, end = picked

st.title("Brazil E-Commerce Dashboard")
st.caption(f"{start:%d %b %Y} to {end:%d %b %Y}")

# key numbers
revenue, items_sold = an.sales_summary(orders, items, start, end)
delivery = an.average_delivery_days(orders, start, end)
score = an.average_review_score(d["order_reviews"], start, end)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Revenue", f"R$ {revenue:,.0f}")
c2.metric("Items sold", f"{items_sold:,}")
c3.metric("Avg delivery time", "-" if delivery is None else f"{delivery:.1f} days")
c4.metric("Avg review score", "-" if score is None else f"{score:.2f} / 5")


def bar_chart(labels, values, xlabel, color):
    fig, ax = plt.subplots(figsize=(8, max(3, len(labels) * 0.35)))
    ax.barh(labels, values, color=color)
    ax.invert_yaxis()
    ax.set_xlabel(xlabel)
    ax.grid(axis="x", alpha=0.3)
    fig.tight_layout()
    return fig


# daily revenue
st.subheader("Daily revenue")
daily = an.daily_revenue(orders, items, start, end)
if daily.empty:
    st.warning("No orders in this range.")
else:
    st.line_chart(daily, x="date", y="revenue")

left, right = st.columns(2)

# payment methods
with left:
    st.subheader("Payment methods")
    pay = an.payment_summary(orders, d["order_payments"], start, end)
    if pay.empty:
        st.warning("No payments in this range.")
    else:
        st.pyplot(bar_chart(pay["payment_type"], pay["total_value"], "Total value (R$)", "#4c78a8"))
        st.dataframe(pay, hide_index=True)

# categories by revenue
with right:
    st.subheader("Categories by revenue")
    cats = an.category_revenue(orders, items, products, translation, start, end)
    top_tab, bottom_tab = st.tabs(["Top 5", "Bottom 5"])
    with top_tab:
        top = cats.head(5)
        st.pyplot(bar_chart(top["category"], top["revenue"], "Revenue (R$)", "#54a24b"))
    with bottom_tab:
        bottom = cats.tail(5).iloc[::-1]
        st.pyplot(bar_chart(bottom["category"], bottom["revenue"], "Revenue (R$)", "#e45756"))

# best category per state
st.subheader("Best-selling category in each state")
by_state = an.top_category_per_state(orders, items, products, translation, d["customers"], start, end)
chart_tab, table_tab = st.tabs(["Chart", "Table"])
with chart_tab:
    if not by_state.empty:
        st.pyplot(bar_chart(by_state["customer_state"] + " - " + by_state["category"],
                            by_state["items_sold"], "Items sold", "#9467bd"))
with table_tab:
    st.dataframe(by_state, hide_index=True)

# review scores
st.subheader("Lowest rated categories")
reviews = an.review_score_by_category(d["order_reviews"], items, products, translation, start, end)
if reviews.empty:
    st.warning("No reviews in this range.")
else:
    low = reviews.head(10)
    st.pyplot(bar_chart(low["category"], low["avg_score"], "Average review score", "#f58518"))

# customer map
st.subheader("Where customers are")
points = an.customer_locations(orders, d["customers"], d["geolocation"], start, end)
if points.empty:
    st.warning("No orders in this range.")
else:
    st.map(points, size=2000)

st.caption("Built by Nathanael Steven Soetrisno")
