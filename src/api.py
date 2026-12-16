from pathlib import Path
from .database import(
    calculate_revenue, 
    calculate_units_sold,
    count_transactions, 
    highest_revenue_day, 
    highest_revenue_product, 
    revenue_by_product,
    revenue_by_date
)
from fastapi import FastAPI

file_dir = Path(__file__).resolve()
base_dir = file_dir.parent.parent
data_dir = base_dir/"data"
src_dir = base_dir/"src"
database_path = data_dir/"transactions.db"

## API SERVER ##
app = FastAPI()

@app.get("/health")
def health_check():
    return {"status" : "running"}

@app.get("/summary")
def summary(): 
    total_revenue = calculate_revenue(database_path)
    units = calculate_units_sold(database_path)
    count = count_transactions(database_path)
    high_in_df = highest_revenue_product(database_path)
    high_in_dict = high_in_df.to_dict(orient="records")[0]
    day_in_df = highest_revenue_day(database_path)
    day_in_dict = day_in_df.to_dict(orient="records")[0]
    return {
            "total_revenue": total_revenue,
            "total_units": units,
            "transaction_count": count,
            "best_product": high_in_dict["product"],
            "best_day" : day_in_dict["date"]
        }

@app.get("/products")
def products(): 
    product_in_df = revenue_by_product(database_path)
    product_in_dict = product_in_df.to_dict(orient="records")
    return product_in_dict

@app.get("/daily")
def daily(): 
    daily_in_df = revenue_by_date(database_path)
    daily_in_dict = daily_in_df.to_dict(orient="records")
    return daily_in_dict
