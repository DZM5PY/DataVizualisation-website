"""
Prepare the summary CSV files used by time-distributions.html.
Run from the website root with: python prepare_time_distributions.py
Requires pandas and openpyxl.
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "raw" / "AIID_Excel_Export-20261130.xlsx"
OUT = ROOT / "data"
OUT.mkdir(exist_ok=True)

incidents = pd.read_excel(SOURCE, sheet_name="Incidents", header=2)
incidents["year"] = pd.to_numeric(incidents["year"], errors="coerce")
incidents["report_count"] = pd.to_numeric(incidents["report_count"], errors="coerce")
subset = incidents[incidents["year"].between(2020, 2026)].copy()

counts = subset.groupby("year").size().reindex(range(2020, 2027), fill_value=0)
pd.DataFrame({"year": counts.index.astype(int), "incident_count": counts.values}).to_csv(
    OUT / "incidents-by-year-2020-2026.csv", index=False
)

top_domains = subset["Risk Domain"].dropna().value_counts().head(5).index
rows = []
for domain in top_domains:
    values = subset.loc[subset["Risk Domain"] == domain, "report_count"].dropna()
    q1, median, q3 = values.quantile(.25), values.median(), values.quantile(.75)
    iqr = q3 - q1
    low_fence, high_fence = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    rows.append({
        "Risk Domain": domain, "n": len(values), "q1": q1, "median": median,
        "q3": q3,
        "lower_whisker": values[values >= low_fence].min(),
        "upper_whisker": values[values <= high_fence].max()
    })
pd.DataFrame(rows).to_csv(OUT / "report-count-by-risk-domain-2020-2026.csv", index=False)

rows = []
for year in range(2020, 2027):
    values = subset.loc[subset["year"] == year, "report_count"].dropna()
    rows.append({
        "year": year, "incident_count": len(values),
        "median_linked_news_articles": values.median(),
        "q1": values.quantile(.25), "q3": values.quantile(.75)
    })
pd.DataFrame(rows).to_csv(OUT / "report-count-by-year-2020-2026.csv", index=False)
