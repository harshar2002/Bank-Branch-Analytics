# Bank Branch Performance Dashboard

This project is a beginner-friendly portfolio example that simulates branch performance analytics for a retail bank. It includes a synthetic dataset, a Python cleaning pipeline, a MySQL load script, SQL analysis queries, and a Streamlit dashboard.

## What is included

- Synthetic branch-performance data for about 40 branches across 6 Indian cities
- Data cleaning in Python with pandas
- MySQL loading using SQLAlchemy and mysql-connector-python
- SQL analysis queries for ranking, cost efficiency, growth trends, and risk detection
- A Streamlit dashboard for interactive exploration

## Project structure

- clean_data.py: cleans the raw CSV and writes a cleaned CSV plus a cleaning log
- load_to_mysql.py: creates a MySQL schema and loads the cleaned data into two tables
- queries.sql: commented SQL queries for the analysis tasks
- app.py: interactive dashboard built with Streamlit
- data/: contains the synthetic raw and cleaned CSV files

## How to run the project

1. Create and activate a Python environment
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```

2. Install dependencies
   ```bash
   pip install -r requirements.txt
   ```

3. Run the cleaning script
   ```bash
   python clean_data.py
   ```

4. Start MySQL locally and create a database or update the connection details in load_to_mysql.py.

5. Load the cleaned data into MySQL
   ```bash
   python load_to_mysql.py
   ```

6. Start the dashboard
   ```bash
   streamlit run app.py
   ```

## Metrics explained

- Total deposits: the sum of deposits across the selected filter
- Total transactions: the count of transactions across the selected filter
- Avg occupancy cost: average rent, utilities, and maintenance cost per branch-month
- At-risk branches: branches with negative deposit growth for two or more consecutive months
- Occupancy cost %: occupancy cost divided by transaction volume, used as a cost-efficiency indicator

## Notes

The dataset intentionally contains a few quality issues such as missing values, duplicate rows, and outlier occupancy costs so the cleaning workflow is easy to explain in interviews.
