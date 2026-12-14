"""Run analytics.sql, export CSVs (Power BI ready), draw charts and write a summary."""
import re
import sqlite3
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

DB = Path("data/placement.db")
OUT, EXPORTS, CHARTS = Path("reports"), Path("reports/exports"), Path("reports/charts")
for p in (EXPORTS, CHARTS):
    p.mkdir(parents=True, exist_ok=True)

con = sqlite3.connect(DB)
sql_text = Path("analytics.sql").read_text()
blocks = [b.strip() for b in re.split(r"(?m)^-- (?=Q\d)", sql_text) if b.strip()]

results = {}
for block in blocks:
    title, _, query = block.partition("\n")
    qid = title.split(".")[0]
    df = pd.read_sql_query(query, con)
    results[qid] = df
    df.to_csv(EXPORTS / f"{qid.lower()}.csv", index=False)

# ---- charts ----
q1 = results["Q1"]
plt.figure(figsize=(7, 4))
plt.bar(q1["branch"], q1["selection_rate_pct"], color="#2563eb")
plt.title("Selection rate by branch (%)"); plt.ylabel("%"); plt.tight_layout()
plt.savefig(CHARTS / "selection_by_branch.png", dpi=130); plt.close()

ORDER = ["below 7.0", "7.0-7.99", "8.0-8.99", "9.0+"]
q3 = results["Q3"].set_index("cgpa_band").reindex(ORDER).dropna().reset_index()
plt.figure(figsize=(7, 4))
plt.bar(q3["cgpa_band"], q3["selection_rate_pct"], color="#16a34a")
plt.title("Selection rate by CGPA band (%)"); plt.ylabel("%"); plt.tight_layout()
plt.savefig(CHARTS / "selection_by_cgpa.png", dpi=130); plt.close()

q5 = results["Q5"]
fig, ax = plt.subplots(figsize=(7, 4))
ax.bar(q5["month"], q5["applications"], color="#94a3b8", label="Monthly")
ax2 = ax.twinx(); ax2.plot(q5["month"], q5["running_total"], color="#ef4444", marker="o", label="Running total")
ax.set_title("Applications per month and running total"); fig.tight_layout()
fig.savefig(CHARTS / "applications_trend.png", dpi=130); plt.close(fig)

# ---- written summary ----
best = q1.iloc[0]; worst = q1.iloc[-1]
lines = [
    "# Placement analytics summary", "",
    f"- Highest selection rate: **{best['branch']}** ({best['selection_rate_pct']}%).",
    f"- Lowest selection rate: **{worst['branch']}** ({worst['selection_rate_pct']}%).",
    f"- CGPA effect: selection rate rises from {q3.iloc[0]['selection_rate_pct']}% "
    f"({q3.iloc[0]['cgpa_band']}) to {q3.iloc[-1]['selection_rate_pct']}% ({q3.iloc[-1]['cgpa_band']}).",
    f"- Total applications analysed: {int(q5['applications'].sum())}.",
    "", "Charts are in reports/charts and Power BI-ready CSVs are in reports/exports.",
]
(OUT / "summary.md").write_text("\n".join(lines))
print("\n".join(lines))
con.close()
