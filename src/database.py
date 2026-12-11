import sqlite3
from pathlib import Path
import pandas as pd 
from .transactions import load_transactions  #relative import for api, remove . to run python code
from fastapi import FastAPI

file_dir = Path(__file__).resolve()
base_dir = file_dir.parent.parent
data_dir = base_dir/"data"
src_dir = base_dir/"src"
database_path = data_dir/"transactions.db"

def create_database(database_path): 
    conn = sqlite3.connect(database_path)
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY,
            date TEXT NOT NULL,
            product TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            unit_price REAL NOT NULL
            )
    """) ##we removed the unique(date, product) contstrain as it excluded multiple orders on the same day
    conn.commit()
    conn.close()

def fill_database(database_path): 
    conn = sqlite3.connect(database_path)
    df = load_transactions(data_dir/"transactions.csv")
    cur = conn.cursor()

    ##deleting previous data and then importing ## 
    cur.execute("DELETE FROM transactions")
    df.to_sql(name="transactions", con = conn, if_exists="append", index=False)
    conn.commit()
    conn.close()     
    

    # ####PROCESSING DataFrame into python unnamed tuples stream ###########
    # ###not usefull now as it exludes multiple orders on the same day ###
    # df = load_transactions(data_dir/"transactions.csv")
    # rows = df[["date", "product", "quantity", "unit_price"]].itertuples(index=False, name=None)

    # ####inserting values with executemany() into database #########
    # with sqlite3.connect(database_path) as conn : 
    #     query = """
    #             INSERT OR IGNORE INTO transactions (date, product, quantity, unit_price) VALUES (?, ?, ?, ?)
    #     """
    #     conn.executemany(query,rows) 

def read_database(database_path) : 
    conn = sqlite3.connect(database_path)
    df = pd.read_sql_query("SELECT * FROM transactions", con=conn)
    conn.close()
    return df

def count_transactions(database_path):
    conn = sqlite3.connect(database_path)
    query= "SELECT COUNT(*) FROM transactions"
    count = conn.execute(query).fetchone()[0] #fetches one line from the query and returns a tuple. We add [0] to access the int value inside Tuple
    conn.close()
    return count

def calculate_revenue(database_path) :
    conn = sqlite3.connect(database_path)
    query= "SELECT SUM(quantity*unit_price) as revenue FROM transactions"
    count = conn.execute(query).fetchone()[0] 
    conn.close()
    return count

def calculate_units_sold(database_path): 
    with sqlite3.connect(database_path) as conn : 
        query = "SELECT SUM(quantity) FROM transactions"
        units = conn.execute(query).fetchone()[0]
    return units

def revenue_by_product(database_path): 
    with sqlite3.connect(database_path) as conn: 
        query = "SELECT product, SUM(quantity*unit_price) as revenue FROM Transactions GROUP BY product"
        byProducts = pd.read_sql_query(query, con=conn) #this way we dont have to pass the column names in the DataFrame function 
    return byProducts

def revenue_by_date(database_path):
    with sqlite3.connect(database_path) as conn: 
        query = "SELECT date, SUM(quantity*unit_price) as revenue FROM Transactions GROUP BY date"
        byDate = pd.read_sql_query(query, con=conn) #this way we dont have to pass the column names in the DataFrame function 
    return byDate

def highest_revenue_product(database_path):
    with sqlite3.connect(database_path) as conn: 
        query = ''' SELECT product, MAX(revenue) as total_revenue
        FROM (
            SELECT product, SUM(quantity*unit_price) as revenue
            FROM transactions GROUP BY product         
        )
        '''
        high = pd.read_sql_query(query, con=conn)
    return high
    
def highest_revenue_day(database_path):
    with sqlite3.connect(database_path) as conn: 
        query = ''' SELECT date, MAX(revenue) as total_revenue
        FROM (
            SELECT date, SUM(quantity*unit_price) as revenue
            FROM transactions GROUP BY date         
        )
        '''
        day = pd.read_sql_query(query, con=conn)
    return day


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


def main(): 
    # create_database(database_path)
    # fill_database(database_path)
    df = read_database(database_path)
    # count = count_transactions(database_path)
    # revenue = calculate_revenue(database_path)
    # units = calculate_units_sold(database_path)
    # byProducts = revenue_by_product(database_path)
    # byDate = revenue_by_date(database_path)
    # high = highest_revenue_product(database_path)
    # day = highest_revenue_day(database_path)
    
    print(df)


if __name__ == "__main__" : 
    main()