"""Generate a reproducible SYNTHETIC campus-placement dataset (raw CSV files).

The data is simulated, not real student data. A fixed random seed makes every run
produce the same files. The simulation includes deliberate data-quality problems
(duplicates, missing values, out-of-range marks, inconsistent text) so the ETL step
has real cleaning work to do.
"""
import random
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

random.seed(42)
OUT = Path("data/raw")
OUT.mkdir(parents=True, exist_ok=True)

BRANCHES = ["CSE", "IT", "ECE", "EEE", "MECH", "CIVIL"]
SECTORS = ["IT Services", "Product", "Core Engineering", "Consulting", "FMCG", "Analytics"]
CATEGORIES = ["Mass Recruiter", "Dream", "Super Dream", "Core"]
# How much each sector prefers each branch (simulated hiring bias)
AFFINITY = {
    "IT Services": {"CSE": 1.0, "IT": 1.0, "ECE": 0.7, "EEE": 0.5, "MECH": 0.3, "CIVIL": 0.2},
    "Product": {"CSE": 1.0, "IT": 0.9, "ECE": 0.5, "EEE": 0.3, "MECH": 0.1, "CIVIL": 0.1},
    "Core Engineering": {"CSE": 0.2, "IT": 0.2, "ECE": 0.9, "EEE": 1.0, "MECH": 1.0, "CIVIL": 0.8},
    "Consulting": {"CSE": 0.9, "IT": 0.9, "ECE": 0.5, "EEE": 0.4, "MECH": 0.4, "CIVIL": 0.3},
    "FMCG": {"CSE": 0.5, "IT": 0.5, "ECE": 0.4, "EEE": 0.5, "MECH": 0.8, "CIVIL": 0.4},
    "Analytics": {"CSE": 1.0, "IT": 0.9, "ECE": 0.6, "EEE": 0.4, "MECH": 0.3, "CIVIL": 0.2},
}

N_STUDENTS, N_COMPANIES, N_APPS = 1200, 40, 9000

students = []
for sid in range(1, N_STUDENTS + 1):
    students.append({
        "student_id": sid,
        "branch": random.choices(BRANCHES, weights=[25, 15, 25, 15, 12, 8])[0],
        "cgpa": round(min(10, max(5.0, random.gauss(7.9, 0.9))), 2),
        "tenth_pct": round(min(100, max(50, random.gauss(86, 8))), 1),
        "twelfth_pct": round(min(100, max(50, random.gauss(84, 9))), 1),
    })

companies = []
for cid in range(1, N_COMPANIES + 1):
    sector = random.choice(SECTORS)
    companies.append({
        "company_id": cid,
        "name": f"Company {cid:02d}",
        "sector": sector,
        "category": random.choices(CATEGORIES, weights=[35, 25, 15, 25])[0],
        "ctc_lpa": round(random.uniform(3.5, 24), 2),
    })
cmap = {c["company_id"]: c for c in companies}
smap = {s["student_id"]: s for s in students}

apps = []
start = date(2026, 8, 1)
for aid in range(1, N_APPS + 1):
    s = smap[random.randint(1, N_STUDENTS)]
    c = cmap[random.randint(1, N_COMPANIES)]
    fit = AFFINITY[c["sector"]][s["branch"]]
    strength = (s["cgpa"] - 5) / 5 * 0.5 + fit * 0.5
    r = random.random()
    if r > 0.30 + strength * 0.60:
        status = "Rejected at screening"
    elif r > 0.08 + strength * 0.35:
        status = "Shortlisted"
    else:
        status = "Selected"
    apps.append({
        "application_id": aid,
        "student_id": s["student_id"],
        "company_id": c["company_id"],
        "applied_on": (start + timedelta(days=random.randint(0, 120))).isoformat(),
        "status": status,
    })

df_s, df_c, df_a = pd.DataFrame(students), pd.DataFrame(companies), pd.DataFrame(apps)

# --- inject realistic data-quality problems for the ETL step to fix ---
df_s.loc[df_s.sample(15, random_state=1).index, "cgpa"] = 14.2          # impossible CGPA
df_s.loc[df_s.sample(20, random_state=2).index, "tenth_pct"] = None     # missing values
df_s["branch"] = df_s["branch"].apply(lambda b: random.choice([b, b.lower(), f" {b} "]) if random.random() < 0.05 else b)
df_s = pd.concat([df_s, df_s.sample(10, random_state=3)])               # duplicate rows
df_a = pd.concat([df_a, df_a.sample(40, random_state=4)])               # duplicate applications
df_a.loc[df_a.sample(25, random_state=5).index, "student_id"] = 99999   # orphan foreign key

df_s.to_csv(OUT / "students.csv", index=False)
df_c.to_csv(OUT / "companies.csv", index=False)
df_a.to_csv(OUT / "applications.csv", index=False)
print(f"students={len(df_s)} companies={len(df_c)} applications={len(df_a)} (raw, with injected errors)")
