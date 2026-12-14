"""ETL pipeline: raw CSV -> cleaned, validated SQLite warehouse + data-quality report."""
import json
import sqlite3
from pathlib import Path

import pandas as pd

RAW, DB = Path("data/raw"), Path("data/placement.db")
report = {}

# ---------- EXTRACT ----------
students = pd.read_csv(RAW / "students.csv")
companies = pd.read_csv(RAW / "companies.csv")
apps = pd.read_csv(RAW / "applications.csv")
report["rows_extracted"] = {"students": len(students), "companies": len(companies), "applications": len(apps)}

# ---------- TRANSFORM: students ----------
students["branch"] = students["branch"].str.strip().str.upper()
before = len(students)
students = students.drop_duplicates(subset="student_id")
report["students_duplicates_removed"] = before - len(students)

bad_cgpa = ~students["cgpa"].between(0, 10)
report["students_invalid_cgpa_removed"] = int(bad_cgpa.sum())
students = students[~bad_cgpa]

missing = students[["tenth_pct", "twelfth_pct"]].isna().any(axis=1)
report["students_missing_marks_removed"] = int(missing.sum())
students = students[~missing]

# ---------- TRANSFORM: applications ----------
before = len(apps)
apps = apps.drop_duplicates(subset="application_id")
report["applications_duplicates_removed"] = before - len(apps)

orphans = ~apps["student_id"].isin(students["student_id"])
report["applications_orphans_removed"] = int(orphans.sum())
apps = apps[~orphans]
apps["applied_on"] = pd.to_datetime(apps["applied_on"]).dt.strftime("%Y-%m-%d")

# ---------- LOAD ----------
DB.parent.mkdir(parents=True, exist_ok=True)
con = sqlite3.connect(DB)
con.executescript(Path("schema.sql").read_text())
students.to_sql("students", con, if_exists="append", index=False)
companies.to_sql("companies", con, if_exists="append", index=False)
apps.to_sql("applications", con, if_exists="append", index=False)
con.commit()

report["rows_loaded"] = {t: con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
                         for t in ("students", "companies", "applications")}
con.close()

Path("reports").mkdir(exist_ok=True)
Path("reports/data_quality_report.json").write_text(json.dumps(report, indent=2))
print(json.dumps(report, indent=2))
