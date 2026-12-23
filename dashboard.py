import pandas as pd 
import streamlit as st 
import requests 
from src.transactions import load_transactions, total_revenue
from datetime import date


def format_month_day(date_str: str) -> str:
    dt = date.fromisoformat(date_str)
    return f"{dt.strftime('%B')} {dt.day}"

default_date = format_month_day(str(date.today()))

st.title("Weekly Sales Dashboard", icon=":material/monitoring:")
st.text(f"Report Generation Date: {default_date}, {date.today().year}")

uploaded_file = st.file_uploader("Upload your Sales data", type=".csv")
st.caption("CSV Files • YYYY-MM-DD dates")
if uploaded_file is not None:
    try : 
        dtfram = load_transactions(uploaded_file)
        st.markdown(f":material/table_chart: **{uploaded_file.name}**")
        st.caption("File Validation Successful")
        st.divider(gap="xxsmall")
        st.header("Uploaded Csv Preview")
        trxn, rev = st.columns(2)
        with trxn: 
            st.metric("Transactions", len(dtfram))
        with rev: 
            st.metric("Total revenue", total_revenue(dtfram))
        st.table(dtfram.head(5))
        st.warning(":material/info: Preview only. Your saved report has not yet been modified.")
        st.divider(gap="xxsmall")
    except ValueError as error: 
        st.markdown(f":material/table_chart: **{uploaded_file.name}**")
        st.warning(f"File Validation Unsuccessful. Error: {error}")
        if st.button("Retry"): 
                st.rerun()




BASE_URL = "http://127.0.0.1:8000"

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

revenue_by_date = response("/daily")
revenue_by_product = response("/products")
df = pd.DataFrame(revenue_by_date)
df["date"] = pd.to_datetime(df["date"], format="%Y-%m-%d")


#Calculating inclusive duration
start_date = df["date"].min()
end_date = df["date"].max()
reporting_days = (end_date - start_date).days + 1

st.header("Existing Saved Report")
if start_date == end_date: 
    st.subheader(f'Reporting period: {start_date.strftime("%B %d, %Y")}')
elif start_date.month == end_date.month and start_date.year == end_date.year :  
    st.subheader(f'Reporting period: {start_date.strftime("%B %d")} - {end_date.strftime("%d")}, {start_date.strftime("%Y")}')
elif start_date.year == end_date.year:
    st.subheader(f'Reporting period: {start_date.strftime("%B %d")} - {end_date.strftime("%B %d")}, {start_date.strftime("%Y")}')
else :
    st.subheader(f'Reporting period: {start_date.strftime("%B %d, %Y")} - {end_date.strftime("%B %d, %Y")}')

if reporting_days == 1:
    st.text(f"Reporting duration: {reporting_days} day")
else:
    st.text(f"Reporting duration: {reporting_days} days")

if reporting_days > 7:
    st.warning("Inclusive Duration more than 7 days")

st.divider(gap="xxsmall")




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


st.subheader("Revenue By Product")
st.bar_chart(revenue_by_product, x="product", y="revenue", x_label="Products", y_label="Revenue (₹)")


st.subheader("Daily Revenue Trend") #df was declared at top
st.line_chart(
    df,
    x="date",
    y="revenue",
    x_label="Date",
    y_label="Revenue (₹)",
)
st.divider(gap="xxsmall")


st.subheader("Product Breakdown")
st.table(revenue_by_product, border="horizontal")
