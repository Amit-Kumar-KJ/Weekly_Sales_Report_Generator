import pandas as pd 
import streamlit as st 
import requests 
from datetime import date


def format_month_day(date_str: str) -> str:
    dt = date.fromisoformat(date_str)
    return f"{dt.strftime('%B')} {dt.day}"

default_date = format_month_day(str(date.today()))

BASE_URL = "http://127.0.0.1:8000"

st.title("Weekly Sales Dashboard", icon=":material/monitoring:")
st.text(f"{default_date}, {date.today().year}. Sample Data")
st.divider(gap="xxsmall")

def response(end_point_str: str):
    try: 
        response = requests.get(
            f"{BASE_URL}{end_point_str}",
            timeout=5
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.ConnectionError: 
        st.error("Could not connect to the backend server. Make sure the API is running.")
    except requests.exceptions.Timeout: 
        st.error("The backend took too long to respond. Please try again.")
    except requests.exceptions.HTTPError as e: 
        st.error(f"Backend returned an error (HTTP {e.response.status_code}).")
    except requests.exceptions.RequestException:
        st.error("Something went wrong while contacting the backend.")

    if st.button("Retry"):
        st.rerun()
    st.stop()

summary = response("/summary")

if summary['best_product'] == None and summary['best_day'] == None :
    st.error("Specified Csv is empty, retry after filling data")
    if st.button("Retry"): 
        st.rerun()
    st.stop()


revenue, units = st.columns(2)
with revenue:
    st.metric(
    "Total Revenue",
    f"₹{summary['total_revenue']:,.0f}", 
    border=True
    )
with units: 
    st.metric(
        "Units Sold",
        f"{summary['total_units']}", 
        border=True
        )

count, product = st.columns(2)
with count: 
    st.metric(
        "Transactions count",
        f"{summary['transaction_count']}",
        border=True
        )
with product: 
    st.metric(
        "Best Product", 
        f"{summary['best_product']}",
        border=True
    )

raw_date = summary['best_day']

st.text(f"Best Sales Day: {format_month_day(raw_date)}")
st.divider(gap="xxsmall")

revenue_by_product = response("/products")
st.header("Revenue By Product")
st.bar_chart(revenue_by_product, x="product", y="revenue", x_label="Products", y_label="Revenue (₹)")

revenue_by_date = response("/daily")
st.header("Daily Revenue Trend")
df = pd.DataFrame(revenue_by_date)
df["date"] = pd.to_datetime(df["date"])

st.line_chart(
    df,
    x="date",
    y="revenue",
    x_label="Date",
    y_label="Revenue (₹)",
)
st.divider(gap="xxsmall")


st.header("Product Breakdown")
st.table(revenue_by_product, border="horizontal")
