from pathlib import Path
import pandas as pd 
import pytest
from src.transactions import (
    total_revenue,
    total_units, 
    revenue_by_product,
    load_transactions,
    best_product,
)

script_path = Path(__file__).resolve()
BASE_DIR = script_path.parent.parent
csv_path = BASE_DIR/"data"/"transactions.csv"

def test_total_revenue(): 
    #Arrange
    df = load_transactions(csv_path)
    total = total_revenue(df)
    
    #Assert
    assert total == 110600

def test_total_units(): 
    #Arrange
    df = load_transactions(csv_path)
    units = total_units(df)

    #Assert 
    assert units == 61

def test_revenue_by_product(): 
    #Arrange 
    df = load_transactions(csv_path)
    byProduct_in_series = revenue_by_product(df)
    
    #Act
    expected_series = pd.Series({
        "Keyboard" : 21600, 
        "Monitor" : 68000, 
        "Mouse" : 21000
    } 
    , name = "revenue" )
    expected_series.index.name = "product"

    #Assert
    pd.testing.assert_series_equal(byProduct_in_series, expected_series, check_dtype=False)

def test_best_product(): 
    df = load_transactions(csv_path)
    best = best_product(df)
    #Assert 
    assert best == "Monitor"

def test_missing_column_in_csv(): 
    #Arrange & Act
    #our function already raises value error in case of missing column
    required = {"date", "product", "quantity", "unit_price"}

    
    #Assert 
    with pytest.raises(ValueError, match="Missing columns : {'unit_price'}"): 
        load_transactions(csv_path)

def test_invalid_numerical_value_in_csv(): 
    with pytest.raises(ValueError): #we can wrap the load_transactions in try and except block then raise custom message
        load_transactions(csv_path)