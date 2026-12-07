"""Prepare the AI-and-security data for the website (run: python prepare_ai_data.py).
Inputs (folder raw/):
  AIID_Excel_Export-20261123.xlsx  - AI Incident Database export, 23 Nov 2026
  Businesses_using_ai_software_or_systems_for_ICT_security.csv - OECD chart data, % of enterprises
  Online_privacy-management_practices_among_individuals.csv    - OECD chart data, % of individuals
Outputs: CSV files in data/
"""
import pandas as pd

# 1. Enterprises using AI for ICT security (header text takes 2 lines)
ict = pd.read_csv("raw/Businesses_using_ai_software_or_systems_for_ICT_security.csv", skiprows=2, encoding="utf-8-sig")
ict.columns = ["country", "all", "large", "small"]
ict["type"] = ict["country"].map(lambda c: "aggregate" if c in ("OECD", "EU27") else "country")
ict.round(2).to_csv("data/ict_security_ai.csv", index=False)

# 2. Privacy practices of individuals (OECD average)
pv = pd.read_csv("raw/Online_privacy-management_practices_among_individuals.csv", skiprows=2, encoding="utf-8-sig")
pv["year"] = pd.to_datetime(pv["Category"]).dt.year
pv = pv.drop(columns="Category").melt(id_vars="year", var_name="practice", value_name="value")
pv.round(2).to_csv("data/privacy_practices.csv", index=False)

# 3. AI Incident Database: header is on row 3 of the sheet
df = pd.read_excel("raw/AIID_Excel_Export-20261123.xlsx", "Incidents", header=2)
df = df[pd.to_numeric(df["Incident ID"], errors="coerce").notna()].copy()
df["year"] = df["year"].astype(int)
d = df[df["year"].between(2020, 2026)]
c = d[d["Risk Domain"].notna()]          # incidents classified with the MIT risk taxonomy

# 3a. intent per year (classified incidents only)
intent = pd.crosstab(c["year"], c["Intent"]).reset_index()
intent["classified"] = intent[["Intentional", "Unintentional", "Other"]].sum(axis=1)
intent.to_csv("data/incident_intent.csv", index=False)

# 3b. share of classified incidents per security-related subdomain and year
short = {"Fraud, scams, and targeted manipulation": "Fraud and scams",
         "Disinformation, surveillance, and influence at scale": "Disinformation and surveillance",
         "Compromise of privacy by obtaining, leaking or correctly inferring sensitive information": "Privacy compromise",
         "AI system security vulnerabilities and attacks": "Attacks on AI systems",
         "Cyberattacks, weapon development or use, and mass harm": "Cyberattacks and weapons"}
sub = c[c["Risk Subdomain"].isin(short)]
tab = pd.crosstab(sub["Risk Subdomain"].map(short), sub["year"]).reindex(columns=range(2021, 2027), fill_value=0)
den = c.groupby("year").size()
share = (tab / den.reindex(tab.columns) * 100).round(1)
out = share.stack().reset_index(); out.columns = ["subdomain", "year", "share"]
out["count"] = tab.stack().values
out.to_csv("data/incident_subdomains.csv", index=False)

# 3c. security-related risk domains per year (for the waffle chart)
sec = c.assign(sec=c["Risk Domain"].isin(["Malicious Actors & Misuse", "Privacy & Security"]))
s = sec.groupby("year")["sec"].agg(security="sum", classified="size").reset_index()
s["all_incidents"] = d.groupby("year").size().values
s.to_csv("data/incident_security.csv", index=False)

print(ict.sort_values("all", ascending=False).reset_index(drop=True).query("type=='country'").reset_index().loc[lambda x: x.country.isin(["Italy"])])
print(intent.to_string(index=False)); print(share.to_string()); print(s.to_string(index=False))
print(pv.pivot(index="practice", columns="year", values="value").round(1))
