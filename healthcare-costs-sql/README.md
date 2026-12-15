# Healthcare Costs in SQL: Who Pays, and What Drives the Bill?

**Tools:** SQL (SQLite 3.53: joins, CTEs, window functions, views), Python (loading and charts only)
**Data:** [Synthea](https://github.com/synthetichealth/synthea) synthetic electronic health records. 1,142 simulated Massachusetts patients, random seed 42. **Synthetic data: no real patients.**
**Analysis window:** encounters and prescriptions from 1 Jan 2017 to 14 Dec 2026.

## Business question
A health plan or hospital finance team wants to know three things:
1. Where does the money go (care settings, drugs, conditions)?
2. Who pays: insurer or patient?
3. Which patients and payers carry the most cost or out-of-pocket risk?

## Headline findings
| # | Finding | Query |
|---|---|---|
| 1 | $138.3M total cost over the window: $123.3M visits and procedures, $15.0M prescriptions. Insurers paid 65.8%. | q01 |
| 2 | **Coverage gap:** insurers paid 72.1% of visit costs but only 14.4% of prescription costs. | q11 |
| 3 | Four commercial payers covered under 10% of drug costs (Cigna 2.9%, Humana 4.6%, Blue Cross Blue Shield 6.0%, Aetna 7.5%). | q12 |
| 4 | Uninsured patients paid $2,313 per encounter out of pocket, against $56 for Medicaid. | q03 |
| 5 | **Cost concentration:** the costliest 5% of patients (52) generated 24.4% of spend, and the top 20% generated 61.5%. | q06 |
| 6 | Patients with type 2 diabetes cost 44.6% more over the window ($186,798 vs $129,170), and those with hypertension 43.3% more. Association only: these patients are also older. | q10 |
| 7 | 13.9% of inpatient stays (51 of 366) were followed by another admission within 30 days. | q08 |
| 8 | Annual encounter cost rose 25.6% from 2017 ($11.10M) to 2025 ($13.94M). | q07 |

## Data quality issue found and fixed
Alteplase (a single-dose clot-busting injection) had 13 of 14 prescriptions that never stopped and kept "dispensing" up to 282 times. Left alone, it adds $136.7M, about 9 times all other prescription spend in the window. That is a simulation artefact, not a real cost, so the `medications_clean` view caps it at one dispense. Every analysis query uses that view. See `sql/02_data_quality.sql`.

## Recommendations (for a health plan in this simulated market)
1. **Close the prescription coverage gap first.** Patients carry 86% of drug cost. Review formularies for the four payers under 10%, starting with chronic cardiovascular drugs (clopidogrel alone is $1.59M, 98.7% paid by patients).
2. **Put case management on the top 5%.** 52 patients drive a quarter of cost. A care-coordination program that cuts their cost by even 10% saves about $3.4M over the period.
3. **Target 30-day readmissions.** Set a baseline of 13.9% and track it monthly.
4. **Fund diabetes and hypertension management.** Both groups cost over 40% more per patient. Test whether adherence programs reduce that, rather than assuming they will.

## Limitations
- Synthetic data. Patterns reflect Synthea's disease and cost models, not a real market. Drug unit prices in Synthea are not real US prices.
- 70.8% of prescription cost has no recorded reason, so the condition-level drug analysis covers only 29% of spend.
- Synthea keeps detailed records for roughly the last 10 years, which is why the window starts in 2017.
- Age-band patient counts overlap, because a patient can move between bands over the window.

## Folder layout
```
sql/01_schema.sql         table design (DDL) with keys and indexes
sql/02_data_quality.sql   5 checks + the medications_clean fix
sql/03_analysis.sql       12 business queries (Q1 to Q12)
scripts/load_to_sqlite.py loads Synthea CSVs into the schema
scripts/run_queries.py    runs every named query, saves results/*.csv
scripts/make_charts.py    builds charts/*.png from the results
results/                  one CSV per query
charts/                   four takeaway charts
docs/LEARNING_NOTES.md    the SQL concepts used, explained with analogies
```

## Reproduce
1. Download `synthea-with-dependencies.jar` from the Synthea GitHub releases (needs Java 17+).
2. `java -jar synthea-with-dependencies.jar -p 1000 -s 42 -cs 42 --exporter.csv.export=true --exporter.fhir.export=false Massachusetts`
3. `python scripts/load_to_sqlite.py output/csv data/synthea.db`
4. `python scripts/run_queries.py data/synthea.db`
5. `python scripts/make_charts.py`

Synthea output can vary between Synthea versions even with the same seed. Results here come from the release published on the run date (14 Dec 2026).
