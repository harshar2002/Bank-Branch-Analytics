# Bank Branch Performance Dashboard

A beginner-friendly portfolio project demonstrating a small data analytics pipeline and an interactive dashboard for bank branch performance.

This repository includes:

- Synthetic branch performance data (raw + cleaned)
- A data cleaning pipeline (`clean_data.py`) with intentional data-quality issues for demonstration
- A MySQL loader (`load_to_mysql.py`) using SQLAlchemy (optional — CSV fallback available)
- Example analysis queries (`queries.sql`)
- An interactive Streamlit dashboard (`app.py`) with CSV fallback when MySQL is unavailable

Project files

- `data/` — contains `bank_branch_performance_raw.csv`, `bank_branch_performance_cleaned.csv`, and `cleaning_log.txt`
- `clean_data.py` — cleans raw data, logs actions, and writes the cleaned CSV
- `load_to_mysql.py` — creates schema/tables and attempts to load cleaned data into MySQL
- `queries.sql` — SQL examples for analysis and reporting
- `app.py` — Streamlit dashboard (reads from MySQL if available, otherwise uses the cleaned CSV)
- `requirements.txt` — Python dependencies

Quick setup

1. Create and activate a virtual environment (Windows PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

2. Install Python dependencies:

```powershell
pip install -r requirements.txt
```

3. Run the cleaner to generate the cleaned CSV:

```powershell
python clean_data.py
```

4. (Optional) Load into MySQL. Edit `load_to_mysql.py` or set environment variables for your DB credentials, then run:

```powershell
python load_to_mysql.py
```

If you do not have MySQL available, the Streamlit app will automatically use `data/bank_branch_performance_cleaned.csv`.

Run the dashboard

```powershell
streamlit run app.py
```

Open http://localhost:8501 in your browser.

Helpful commands

- Re-run cleaning and confirm output:

```powershell
python clean_data.py
ls data\*.csv
```

- Create a local MySQL using Docker (recommended for testing):

```powershell
docker run --name bank-mysql -e MYSQL_ROOT_PASSWORD=Passw0rd -e MYSQL_DATABASE=bank_branch_analytics -p 3306:3306 -d mysql:8.0
```

Troubleshooting

- MySQL access denied: ensure your credentials are correct, or run a local MySQL container with the command above. If using a cloud DB, allow local connections and update `load_to_mysql.py`.
- Streamlit layout overlaps: the app tries to use responsive CSS, but behavior can vary by browser/viewport. If elements overlap for you, capture a screenshot or tell me your browser width/height and I will adjust `app.py` to stack cards on narrow screens.
- Missing packages: run `pip install -r requirements.txt` and ensure you're using the activated `.venv`.

Repository and contribution

If you want this repository pushed to GitHub, provide the remote HTTPS URL (for example `https://github.com/<username>/<repo>.git`) and I can add the remote and push the `main` branch from this environment. Alternatively, run the following locally:

```bash
git init
git add .
git commit -m "Initial commit: Bank Branch Performance Dashboard"
git branch -M main
git remote add origin https://github.com/<username>/<repo>.git
git push -u origin main
```

Notes on the data and learning goals

- The raw CSV intentionally contains duplicates, missing values, and outliers so you can step through common cleaning techniques (deduplication, median imputation, IQR-based outlier clipping and flagging).
- The loader demonstrates basic SQLAlchemy usage and a simple relational schema split between `branches` and `monthly_performance`.

Contact / next steps

If you'd like, I can:

- Improve the README further with screenshots and example outputs
- Adjust `app.py` responsive layout based on your screenshot
- Push this repo to GitHub (provide remote or allow `gh`)

Enjoy exploring the dashboard! Report any UI issues and I will patch them quickly.

