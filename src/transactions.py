import pandas as pd
import numpy as np

ISO_DATE_PATTERN = r"[0-9]{4}-[0-9]{2}-[0-9]{2}"

def validate_date(df: pd.DataFrame) -> None: 
    if not df["date"].str.fullmatch(ISO_DATE_PATTERN).all():
        raise ValueError("All dates must use strict YYYY-MM-DD format.")
    pd.to_datetime(df["date"], format="%Y-%m-%d", errors="raise")

    
def load_transactions(filepath):
    df = pd.read_csv(filepath, dtype={"date": str}) #Reads csv values and converts date to string type during import itself
    if df.empty: 
        raise ValueError("CSV contains no transactions")

    required = {"date", "product", "quantity", "unit_price"}   #directory of required values in csv columns
    if not required.issubset(df.columns):  
        raise ValueError(f"Missing columns : {required- set(df.columns)}")
    
    if df.isna().any().any():  #df.isna() converts the dataframe to boolean table, .any() check if any row is true , next .any() checks if any of the cummulated columns are true
        raise ValueError("Some Empty values are there in csv")

## we use isna() before using to_numeric as to_numeric passes NaN values as zero hence we will have wrong output
    df["quantity"] = pd.to_numeric(df["quantity"], errors = "raise")
    df["unit_price"] = pd.to_numeric(df["unit_price"], errors="raise") 
    #Checking for infinite values 
    if not np.isfinite(df["unit_price"]).all(): 
        raise ValueError("Infinte value in Unit Price")
    if not np.isfinite(df["quantity"]).all(): 
        raise ValueError("Infinte value in Quantity")

    #Convert date to standard format ##NOT USING THIS,  INSTEAD using a full match on input data itself
    # df["date"] = pd.to_datetime(df["date"],format="%Y-%m-%d" ,errors="raise").dt.strftime("%Y-%m-%d")
    validate_date(df)

    return df

def total_revenue(df):
    total = (df["quantity"]*df["unit_price"]).sum()
    return total

def total_units(df):
    units = df["quantity"].sum()
    return units

def revenue_by_product(df):
    df["revenue"] = df["quantity"] * df["unit_price"]
    byProduct = df.groupby(df["product"])["revenue"].sum()   #[["revenue"]] returns a dataframe, while ["revenue"] returns a series. We are returning a series here
    return byProduct

def revenue_by_day(df):
    byDate= (df["quantity"] * df["unit_price"]).groupby(df["date"]).sum()
    return byDate

def best_product(df):
    byProduct = revenue_by_product(df)
    best =  byProduct.idxmax()
    return best

def export_report(report_text:str, byProduct:pd.Series, byDate:pd.Series) -> None:
    with open("../reports/weekly_report.txt", "w") as file : #exporting summary in txt file
        file.write(report_text)
    #we have byproduct and bydate in series. We w
    byProduct.to_csv("../reports/revenue_by_product.csv")
    byDate.rename("revenue").to_csv("../reports/revenue_by_date.csv")




def main() : 
    try: 
        df = load_transactions("data/transactions.csv")
    except FileNotFoundError: 
        print("Specified file does not exist")
        return 
    except ValueError as error: 
        print(f"ValueError: {error}")
        return


    total = total_revenue(df)
    units = total_units(df)
    byProducts = revenue_by_product(df)
    byDate = revenue_by_day(df)
    best = best_product(df)
    report_text = (
        f"===============WEEKLY SALES REPORT==================\n"
        f"total revenue        : {total}\n"
        f"total units          : {units}\n"
        f"revenue by products  :\n{byProducts.to_string()}\n"
        f"revenue by date      :\n{byDate.to_string()}\n"
        f"best product         : {best}\n"
        f"===================================================="
    )
    
    
    print(report_text)
    # export_report(report_text, byProducts, byDate)

if __name__ == "__main__": 
    main()
