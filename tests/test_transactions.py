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

def test_missing_column_in_csv(tmp_path): 
    # Arrange
    csv_file = tmp_path / "missing_column.csv"

    csv_file.write_text(
        "date,product,quantity\n"
        "2026-12-01,Keyboard,3\n",
        encoding="utf-8"
    )

    # Act and Assert
    with pytest.raises(ValueError, match="unit_price"):
        load_transactions(csv_file)

def test_invalid_numerical_value_in_csv(tmp_path): 
    # Arrange
    csv_file = tmp_path / "missing_column.csv"

    csv_file.write_text(
        "date,product,quantity\n"
        "2026-12-01,Keyboard,3\n",
        encoding="utf-8"
    )

    # Act and Assert
    with pytest.raises(ValueError, match="unit_price"):
        load_transactions(csv_file)