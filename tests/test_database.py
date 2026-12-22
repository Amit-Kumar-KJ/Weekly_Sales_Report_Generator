import pytest
from src.transactions import load_transactions
import pandas as pd 
from textwrap import dedent
from src.database import (
    create_database,
    fill_database,
    read_database, 
    calculate_revenue,
    calculate_units_sold,
    count_transactions, 
    highest_revenue_product
)
SAMPLE_CSV = '''date,product,quantity,unit_price
2026-12-17,Keyboard,2,1000
2026-12-17,Keyboard,3,1000
2026-12-17,Mouse,4,500
'''

@pytest.fixture
def file_paths(tmp_path): 
    csv_file = tmp_path/"sales.csv"
    csv_file.write_text(dedent(SAMPLE_CSV).strip(), encoding = "utf-8")  #first we dedent the text (removes common whitespace/tabs in all rows) then we  strip trailing and preceeding whitespaces
    test_db = tmp_path/"sales.db"
    create_database(test_db)
    fill_database(test_db, csv_file) #filling database once
    return csv_file, test_db

@pytest.fixture
def empty_csv_file(tmp_path): 
    empty_csv = tmp_path/"empty_csv.csv"
    EMPTY_CSV = "date,product,quantity,unit_price"
    empty_csv.write_text(dedent(EMPTY_CSV).strip(), encoding="utf-8")
    return empty_csv

def test_multiple_same_day_order(file_paths): 
    csv_file , test_db = file_paths
    
    df = read_database(test_db)
    expected = pd.read_csv(csv_file, dtype={"unit_price": "float64"})
    pd.testing.assert_frame_equal(df.drop(columns=["id"]), expected)

def test_import_same_csv_twice(file_paths): 
    csv_file , test_db = file_paths
    #already imported once in fixture
    fill_database(test_db, csv_file) #importing twice
    df = read_database(test_db)
    expected = pd.read_csv(csv_file, dtype={"unit_price": "float64"})
    pd.testing.assert_frame_equal(df.drop(columns=["id"]), expected)

def test_total_revenue(file_paths): 
    csv_file , test_db = file_paths
    count = calculate_revenue(test_db)
    expected = float(7000)
    assert count == expected

def test_total_units(file_paths):
    csv_file , test_db = file_paths
    units = calculate_units_sold(test_db)
    expected = 9
    assert units == expected

def test_best_product(file_paths): 
    csv_file , test_db = file_paths
    high = highest_revenue_product(test_db) #returns dataframe with product and total_revenue
    best_product = high["product"][0]
    expected = "Keyboard"
    assert best_product == expected

def test_empty_csv_preserves_existing_data(file_paths, empty_csv_file):
    csv_file, test_db = file_paths
    expected = read_database(test_db)
    
    #Creating empty csv file with only headers 
    empty_csv = empty_csv_file
    
    #Assert that value error is raised 
    with pytest.raises(ValueError, match="CSV contains no transactions"): #checks error raised by load_transactions function
        fill_database(test_db, empty_csv)

    #Assert existing records remains safe
    pd.testing.assert_frame_equal(read_database(test_db), expected, check_dtype=True) #checks if the data was protected from being delete and whether empty csv was rejected with error

def test_invalid_date_preserves_existing_data(file_paths):
    #Arrange
    csv_file, test_db = file_paths
    data_with_wrong_dates = '''
        date,product,quantity,unit_price
        2026-12-19,Monitor,4,500
        2026-02-30,Monitor,5,600
        2026-13-01,Monitor,6,700
    '''
    csv_file.write_text(dedent(data_with_wrong_dates).strip(), encoding= "utf-8")  
    expected = read_database(test_db)

    #Act
    with pytest.raises(ValueError):  #makes sure that value error is raised to time format mismatch
        fill_database(test_db, csv_file)
    #Assert 
    pd.testing.assert_frame_equal(read_database(test_db), expected)

def test_numeric_date_preserves_existing_data(file_paths):
    csv_file, test_db = file_paths
    data_with_wrong_dates = '''
        date,product,quantity,unit_price
        20261219,Monitor,5,600
    '''
    csv_file.write_text(dedent(data_with_wrong_dates).strip(), encoding= "utf-8")  
    expected = read_database(test_db)

    #Act
    with pytest.raises(ValueError, match="All dates must use strict YYYY-MM-DD format."): #makes sure that value error is raised to time format mismatch
        fill_database(test_db, csv_file)
    #Assert 
    pd.testing.assert_frame_equal(read_database(test_db), expected)

def test_ambiguous_date_preserves_existing_data(file_paths): 
    csv_file, test_db = file_paths
    data_with_wrong_dates = '''
        date,product,quantity,unit_price
        01/12/2026,Monitor,5,600
    '''
    csv_file.write_text(dedent(data_with_wrong_dates).strip(), encoding= "utf-8")  
    expected = read_database(test_db)

    #Act
    with pytest.raises(ValueError, match="All dates must use strict YYYY-MM-DD format."): #makes sure that value error is raised to time format mismatch
        fill_database(test_db, csv_file)
    #Assert 
    pd.testing.assert_frame_equal(read_database(test_db), expected)

def test_impossible_date_preserves_existing_data(file_paths): 
    csv_file, test_db = file_paths
    data_with_wrong_dates = '''
        date,product,quantity,unit_price
        2026-02-30,Monitor,5,600
    '''
    csv_file.write_text(dedent(data_with_wrong_dates).strip(), encoding= "utf-8")  
    expected = read_database(test_db)

    #Act
    with pytest.raises(ValueError, match="day is out of range for month"): #makes sure that value error is raised to time format mismatch
        fill_database(test_db, csv_file)
    #Assert 
    pd.testing.assert_frame_equal(read_database(test_db), expected)

def test_valid_leap_year_adds_to_database(file_paths): 
    csv_file, test_db = file_paths
    data = '''
        date,product,quantity,unit_price
        2028-02-29,Test Product,5,600
    '''
    csv_file.write_text(dedent(data).strip(), encoding= "utf-8")  
    fill_database(test_db, csv_file)
    revenue = calculate_revenue(test_db)
    assert revenue == 3000