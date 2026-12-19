import sqlite3
import pytest
import pandas as pd 
from src import api  #needed for monkeypatch
from fastapi.testclient import TestClient
from src.api import app
from src.transactions import load_transactions
from src.database import fill_database, create_database

# client = TestClient(app)  #this is how to simply run a TestClient and test with pytest, But we need temp database as well ->
# def test_health():
#     response = client.get("/health")

#     assert response.status_code == 200
#     assert response.json() == {
#         "status": "running"
#     }

SAMPLE_CSV = """date,product,quantity,unit_price
2026-12-01,Keyboard,3,1200
2026-12-01,Mouse,5,600
2026-12-02,Monitor,2,8500
2026-12-02,Keyboard,4,1200
2026-12-03,Mouse,8,600
2026-12-03,Monitor,1,8500
2026-12-04,Keyboard,6,1200
2026-12-04,Mouse,10,600
2026-12-05,Monitor,3,8500
2026-12-05,Keyboard,5,1200
2026-12-06,Mouse,12,600
2026-12-07,Monitor,2,8500
"""

@pytest.fixture()  #decorates the client 
def client(tmp_path, monkeypatch) :  
    #create synthatic csv and create isolated SQLite DB path 
    csv_file = tmp_path / "synthatic_sales.csv"
    csv_file.write_text(SAMPLE_CSV.strip(), encoding = "utf-8") #writes the csv file with data 
    test_db = tmp_path / "test_sales.db"

    #filling (populating) the DB with our earlier functions 
    create_database(test_db)
    df = load_transactions(csv_file)
    fill_database(test_db, csv_file)

    #Temporarily redirect the API to test_db 
    monkeypatch.setattr(api, "database_path", str(test_db)) #monkeypatch needs the string for path, it cant handle path objects

    with TestClient(app) as test_client: #we yield the test_client for pytest to work
        yield test_client 

    app.dependency_overrides.clear()  #clear the fake dependencies after pytest ends


@pytest.fixture
def empty_client(tmp_path, monkeypatch): 
    csv_file = tmp_path / "empty_sales.csv"
    EMPTY_CSV = """date,product,quantity,unit_price"""
    csv_file.write_text(EMPTY_CSV.strip(), encoding = "utf-8") #writes the csv file with heading only 
    empty_db = tmp_path / "empty_sales.db"

    #adding headers to database 
    df = pd.read_csv(csv_file)
    create_database(empty_db)
    # fill_database(empty_db, csv_file) #Dont pass it of value error will be raised
    #Temporarily redirect the API to test_db 
    monkeypatch.setattr(api, "database_path", str(empty_db)) #monkeypatch needs the string for path, it cant handle path objects

    with TestClient(app) as test_client: #we yield the test_client for pytest to work
        yield test_client 

    app.dependency_overrides.clear()  #clear the fake dependencies after pytest ends


#start the test_function and now use fake database 
def test_health(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "running"}


def test_summary(client): 
    response = client.get("/summary")  
    assert response.status_code == 200 
    data = response.json()
    assert data["total_revenue"] == 110600
    assert data["total_units"] == 61
    assert data["transaction_count"] == 12
    assert data["best_product"] == "Monitor"
    assert data["best_day"] == "2026-12-05"

def test_products(client): 
    response = client.get("/products")
    assert response.status_code == 200 
    data = response.json()
    assert data == [
    {
        "product": "Keyboard",
        "revenue": 21600
    },
    {
        "product": "Monitor",
        "revenue": 68000
    },
    {
        "product": "Mouse",
        "revenue": 21000
    }
    ]

def test_daily(client): 
    response = client.get("/daily")
    assert response.status_code == 200

    data = response.json()
    assert data == [
    {
        "date": "2026-12-01",
        "revenue": 6600
    },
    {
        "date": "2026-12-02",
        "revenue": 21800
    },
    {
        "date": "2026-12-03",
        "revenue": 13300
    },
    {
        "date": "2026-12-04",
        "revenue": 13200
    },
    {
        "date": "2026-12-05",
        "revenue": 31500
    },
    {
        "date": "2026-12-06",
        "revenue": 7200
    },
    {
        "date": "2026-12-07",
        "revenue": 17000
    }
    ]

def test_empty_database(empty_client):
    response = empty_client.get("/summary")
    assert response.status_code == 200 
    data = response.json()
    assert data["total_revenue"] == 0
    assert data["total_units"] == 0
    assert data["transaction_count"] == 0
    assert data["best_product"] == None
    assert data["best_day"] == None
