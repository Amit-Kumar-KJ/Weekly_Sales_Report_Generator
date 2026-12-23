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

@pytest.fixture
def sample_df():
    return pd.DataFrame({
        "date": ["2026-12-01", "2026-12-01"],
        "product": ["Keyboard", "Mouse"],
        "quantity": [3, 5],
        "unit_price": [1200, 600]
    })

def test_total_revenue(sample_df): 
    #Arrange
    total = total_revenue(sample_df)
    
    #Assert
    assert total == 6600

def test_total_units(sample_df): 
    #Arrange
    units = total_units(sample_df)

    #Assert 
    assert units == 8

def test_revenue_by_product(sample_df): 
    #Arrange 
    byProduct_in_series = revenue_by_product(sample_df)
    
    #Act
    expected_series = pd.Series({
        "Keyboard" : 3600,  
        "Mouse" : 3000
    } 
    , name = "revenue" )
    expected_series.index.name = "product"

    #Assert
    pd.testing.assert_series_equal(byProduct_in_series, expected_series, check_dtype=False)

def test_best_product(sample_df): 
    best = best_product(sample_df)
    #Assert 
    assert best == "Keyboard"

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
        "date,product,quantity,unit_price\n"
        "2026-12-01,Keyboard,abc,1200\n",
        encoding="utf-8"
    )

    # Act and Assert
    with pytest.raises(ValueError):
        load_transactions(csv_file)

def test_infinite_unit_price(tmp_path): 
    #Arrange
    text = '''date,product,quantity,unit_price
2026-12-23,Monitor,5,inf'''
    csv_file = tmp_path/"infinite_unit_price.csv"

    #Act 
    csv_file.write_text(text, encoding="utf-8")
    with pytest.raises(ValueError, match="Infinte value in Unit Price"):
        load_transactions(csv_file)

def test_infinite_quantity(tmp_path): 
    #Arrange
    text = '''date,product,quantity,unit_price
2026-12-23,Monitor,inf,1200'''
    csv_file = tmp_path/"infinite_unit_price.csv"

    #Act 
    csv_file.write_text(text, encoding="utf-8")
    with pytest.raises(ValueError, match="Infinte value in Quantity"):
        load_transactions(csv_file)