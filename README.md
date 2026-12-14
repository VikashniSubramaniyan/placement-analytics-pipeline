# Placement Analytics Pipeline

An end-to-end data project: a Python **ETL pipeline** loads raw placement data into a validated **SQL warehouse**, runs **advanced SQL analytics**, and produces charts and Power BI-ready exports.

> The dataset is **synthetic** (generated with a fixed random seed). It simulates a placement season of about 1,200 students, 40 companies and 9,000 applications, including deliberate data-quality errors. No real student data is used.

## Pipeline

```
generate_data.py  ->  data/raw/*.csv   (raw files with duplicates, missing values, bad marks, orphan keys)
etl.py            ->  data/placement.db (clean SQLite warehouse built from schema.sql)
analytics.sql     ->  7 analytical queries
report.py         ->  reports/ (charts, CSV exports, summary.md)
```

## What each step does
- **Extract / Transform:** reads CSVs with pandas, removes duplicate rows, rejects impossible CGPA values, drops rows with missing marks, standardises text (branch names) and removes applications that point to students that do not exist.
- **Load:** creates a normalised schema (primary keys, foreign keys, CHECK constraints, indexes) and loads the clean data. A data-quality report is written to `reports/data_quality_report.json`.
- **Analytics (SQL):** `JOIN`, `GROUP BY`, `HAVING`, `CASE WHEN`, CTEs, and window functions (`RANK`, `ROW_NUMBER`, `SUM() OVER`, `LAG`).
- **Reporting:** matplotlib charts and CSV files that can be loaded directly into Power BI.

## Run it
```bash
pip install -r requirements.txt
python generate_data.py
python etl.py
python report.py
```

## Example questions answered
1. Which branch has the highest shortlist and selection rate?
2. How does CGPA affect the selection rate?
3. Which companies have the best selection rate within each sector? (`RANK() OVER PARTITION BY`)
4. How do applications trend month by month, with a running total? (`SUM() OVER`, `LAG`)
5. Which students applied to 10+ companies without any selection?

## Tech
Python, pandas, SQLite, SQL (CTEs and window functions), matplotlib.
