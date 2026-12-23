# Weekly sales report generator 
This is an Automated sales report generator, it takes input in csv format and return the properly formated analysis report 

## Feature 
- Validates required columns and numeric field values on csv ingestion 
- Aggregates  total and per-product revenue using pandas 
- Includes automated unit tests for valid inputs and malformed data 
- Includes Streamlit dashboard with dynamic date as per csv input. 
- Has a Date verification functions, checks for YYYY-MM-DD format strictly. Raises error for all other format 
- User can upload csv file and preview it before adding to database. Also has file validation tests  

## Project Structure
```text
project_root/
├── data/
│   ├── sales.csv
│   └── transactions.csv      
├── reports/
|
├── src/
|   ├── __init.py
|   ├── api.py
|   ├── database.py    # CSV to SQL using sqliet3 
|   ├── sales.py
|   └── transactions.py   # CSV loading, validation, and revenue logic
├──tests/
|   ├── test_api.py
|   ├── test_database.py
|   └──test_transactions.py
├── requirements.txt
└── README.md
```
## Installation
1. Clone the repository and enter the project folder:
   ```bash
   git clone https://github.com/Amit-Kumar-KJ/Weekly_Sales_Report_Generator
   cd Weekly_Sales_Report_Generator
   ```
2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   # Windows (PowerShell):
   venv\Scripts\Activate.ps1
   # macOS / Linux:
   source venv/bin/activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Simple steps to get started 
1. Input CSV files must include the columns `date`, `product`, `quantity`, and `unit_price`.
2. Rename you csv file as transactions.csv and paste it in `data/` 
3. Run the below command to set up database
```python
python -c "from src.database import create_database, fill_database, database_path, csv_path; create_database(database_path); fill_database(database_path, csv_path)"
```

4. Start the FastAPI endpoint using the following command from root directory : 
```python
venv\Scripts\python.exe -m uvicorn src.api:app --reload  
```
5. Open web-browser and paste http://127.0.0.1:8000/docs in the url bar to test endpoints
6. While keeping the previous terminal open, Create OR open another terminal run following command for streamlit dashboard with all the metrics for data. (Run from root directory)
```python
python -m streamlit run dashboard.py 
```
This should open a new page in your default web-browser 
7. Streamlit dashboard has metrics displayed via /summary /products & /daily endpoints. It also includes dynamics dates for reports beings shown. 

## Running Tests
Execute the test suite from the project root:
```bash
python -m pytest
```
## Starting the API server 
Execute from root folder 
```bash 
venv\Scripts\python.exe -m uvicorn src.api:app --reload  
```
Go to http://127.0.0.1:8000/docs to check the API endpoints 