from io import BytesIO, StringIO
import pandas as pd 
import pytest
from src.transactions import load_transactions
from src.database import (
    create_database,
    fill_database,
    read_database, 
    calculate_revenue,
    calculate_units_sold,
    count_transactions, 
    highest_revenue_product
)


def test_valid_uploaded_csv():
    #Arrange
    csv_data = """date,product,quantity,unit_price
2026-12-19,Monitor,5,600
2026-12-20,Keyboard,2,1000
"""
    uploaded_file = BytesIO(csv_data.encode("utf-8"))

    #Act 
    df = load_transactions(uploaded_file)

    #Assert 
    assert len(df) == 2 
    assert df["quantity"].sum() == 7 
    assert df["product"].iloc[0] == "Monitor"

def test_empty_uploaded_csv(): 
    #Arrange 
    csv_data = """date,product,quantity,unit_price
"""
    uploaded_file = BytesIO(csv_data.encode("utf-8"))

    #Act & Assert
    with pytest.raises(ValueError, match="CSV contains no transactions"):
        df = load_transactions(uploaded_file)

def test_missing_required_column(): 
    #Arrange 
    csv_data = """date,product,quantity
2026-12-19,Monitor,5
"""
    uploaded_file = BytesIO(csv_data.encode("utf-8"))

    #Act and Assert
    with pytest.raises(ValueError, match="Missing columns : {'unit_price'}"):
        df = load_transactions(uploaded_file)

def test_invalid_date_in_uploaded_file(): 
    #Arrange 
    csv_data = """date,product,quantity,unit_price
19/12/2026,Monitor,5,600
"""
    uploaded_file = BytesIO(csv_data.encode("utf-8"))

    #Act and Assert
    with pytest.raises(ValueError, match="All dates must use strict YYYY-MM-DD format."):
        df = load_transactions(uploaded_file)

def test_preview_preserves_existing_data(tmp_path):
    #Arrange 
    SAMPLE_CSV = '''date,product,quantity,unit_price
2026-12-17,Keyboard,2,1000
2026-12-17,Keyboard,3,1000
2026-12-17,Mouse,4,500
'''
    csv_file = tmp_path/"sales.csv"
    csv_file.write_text(SAMPLE_CSV.strip(), encoding = "utf-8")
    test_db = tmp_path/"sales.db"
    create_database(test_db)
    fill_database(test_db, csv_file) #filling database once

    before = read_database(test_db)

    #Creating a different uploaded file
    NEW_CSV = '''date,product,quantity,unit_price
2026-12-17,Keyboard,2,1000
2026-12-17,Keyboard,3,1000
2026-12-17,Mouse,4,500
2026-12-19,Monitor,5,600
'''
    uploaded_file = BytesIO(NEW_CSV.encode("utf-8"))

    #Act 
    preview_df = load_transactions(uploaded_file)
    
    # Assert
    after = read_database(test_db)

    pd.testing.assert_frame_equal(before, after)

    