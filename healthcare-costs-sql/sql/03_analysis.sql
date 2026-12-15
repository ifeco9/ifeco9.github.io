-- 03_analysis.sql
-- Business question: in the last 10 years of records, what drives healthcare cost,
-- who pays for it, and where are patients most exposed to out-of-pocket spending?
-- Analysis window: encounters and prescriptions starting 2017-01-01 or later (data runs to 2026-12-14).

DROP VIEW IF EXISTS enc;
CREATE VIEW enc AS
SELECT e.*, p.name AS payer_name,
       total_claim_cost - payer_coverage AS patient_paid
FROM encounters e
JOIN payers p ON p.id = e.payer
WHERE e.start_ts >= '2017-01-01';

DROP VIEW IF EXISTS meds;
CREATE VIEW meds AS
SELECT m.*, p.name AS payer_name,
       totalcost - payer_coverage AS patient_paid
FROM medications_clean m
JOIN payers p ON p.id = m.payer
WHERE m.start_ts >= '2017-01-01';

-- Q1. Headline KPIs
-- name: q01_kpis
SELECT
    (SELECT COUNT(DISTINCT patient) FROM enc)                       AS patients_seen,
    (SELECT COUNT(*) FROM enc)                                      AS encounters,
    (SELECT ROUND(SUM(total_claim_cost)) FROM enc)                  AS encounter_cost,
    (SELECT ROUND(SUM(totalcost)) FROM meds)                        AS medication_cost,
    ROUND(((SELECT SUM(payer_coverage) FROM enc) + (SELECT SUM(payer_coverage) FROM meds)) * 100.0
          / ((SELECT SUM(total_claim_cost) FROM enc) + (SELECT SUM(totalcost) FROM meds)), 1) AS pct_paid_by_insurer;

-- Q2. Cost by care setting (encounter class)
-- name: q02_cost_by_setting
SELECT encounterclass,
       COUNT(*)                                             AS encounters,
       ROUND(SUM(total_claim_cost))                         AS total_cost,
       ROUND(AVG(total_claim_cost))                         AS avg_cost,
       ROUND(100.0 * SUM(total_claim_cost) / SUM(SUM(total_claim_cost)) OVER (), 1) AS pct_of_cost,
       ROUND(100.0 * SUM(payer_coverage) / SUM(total_claim_cost), 1) AS pct_covered
FROM enc
GROUP BY encounterclass
ORDER BY total_cost DESC;

-- Q3. Payer mix: how much of each payer's members' bills does the payer actually cover?
-- name: q03_payer_coverage
SELECT payer_name,
       COUNT(DISTINCT patient)                                   AS patients,
       COUNT(*)                                                  AS encounters,
       ROUND(SUM(total_claim_cost))                              AS billed,
       ROUND(100.0 * SUM(payer_coverage) / SUM(total_claim_cost), 1) AS pct_covered,
       ROUND(SUM(patient_paid) / COUNT(*), 0)                    AS patient_paid_per_encounter
FROM enc
GROUP BY payer_name
ORDER BY pct_covered DESC;

-- Q4. Top 10 medications by total cost, with running share of all medication spend (Pareto)
-- name: q04_top_medications
WITH drug AS (
    SELECT description, COUNT(*) AS prescriptions, SUM(dispenses) AS dispenses,
           SUM(totalcost) AS cost, SUM(patient_paid) AS patient_paid
    FROM meds GROUP BY description
),
ranked AS (
    SELECT *, RANK() OVER (ORDER BY cost DESC) AS rnk,
           SUM(cost) OVER (ORDER BY cost DESC ROWS UNBOUNDED PRECEDING) * 100.0 / SUM(cost) OVER () AS cum_pct
    FROM drug
)
SELECT rnk, description, prescriptions, dispenses, ROUND(cost) AS cost,
       ROUND(100.0 * patient_paid / cost, 1) AS pct_paid_by_patient, ROUND(cum_pct, 1) AS cumulative_pct
FROM ranked WHERE rnk <= 10 ORDER BY rnk;

-- Q5. Which conditions drive medication spend? (the condition the drug was prescribed for)
-- name: q05_med_cost_by_condition
SELECT COALESCE(reasondescription, '(no reason recorded)') AS condition,
       COUNT(DISTINCT patient) AS patients,
       ROUND(SUM(totalcost))   AS medication_cost,
       ROUND(SUM(totalcost) / COUNT(DISTINCT patient)) AS cost_per_patient,
       ROUND(100.0 * SUM(totalcost) / SUM(SUM(totalcost)) OVER (), 1) AS pct_of_med_cost
FROM meds
GROUP BY condition
ORDER BY medication_cost DESC
LIMIT 10;

-- Q6. Cost concentration: what share of spend comes from the costliest 5% of patients?
-- name: q06_cost_concentration
WITH per_patient AS (
    SELECT patient, SUM(cost) AS cost FROM (
        SELECT patient, total_claim_cost AS cost FROM enc
        UNION ALL
        SELECT patient, totalcost FROM meds
    ) GROUP BY patient
),
bands AS (SELECT patient, cost, NTILE(20) OVER (ORDER BY cost DESC) AS vigintile FROM per_patient)
SELECT CASE WHEN vigintile = 1 THEN 'Top 5%'
            WHEN vigintile <= 4 THEN 'Next 15%'
            WHEN vigintile <= 10 THEN 'Next 30%'
            ELSE 'Bottom 50%' END                      AS patient_group,
       COUNT(*)                                        AS patients,
       ROUND(SUM(cost))                                AS cost,
       ROUND(100.0 * SUM(cost) / (SELECT SUM(cost) FROM per_patient), 1) AS pct_of_cost,
       ROUND(AVG(cost))                                AS avg_cost_per_patient
FROM bands
GROUP BY patient_group
ORDER BY MIN(vigintile);

-- Q7. Yearly trend with year-on-year growth (2026 excluded: year not complete)
-- name: q07_yearly_trend
WITH yr AS (
    SELECT substr(start_ts, 1, 4) AS year, COUNT(*) AS encounters,
           SUM(total_claim_cost) AS cost, SUM(patient_paid) AS patient_paid
    FROM enc WHERE start_ts < '2026-01-01'
    GROUP BY year
)
SELECT year, encounters, ROUND(cost) AS encounter_cost,
       ROUND(100.0 * (cost - LAG(cost) OVER (ORDER BY year)) / LAG(cost) OVER (ORDER BY year), 1) AS yoy_cost_pct,
       ROUND(100.0 * patient_paid / cost, 1) AS pct_paid_by_patient
FROM yr ORDER BY year;

-- Q8. 30-day hospital readmissions (inpatient stay followed by another inpatient stay within 30 days)
-- name: q08_readmissions
WITH stays AS (
    SELECT patient, start_ts, stop_ts, total_claim_cost,
           LEAD(start_ts) OVER (PARTITION BY patient ORDER BY start_ts) AS next_admit
    FROM enc WHERE encounterclass = 'inpatient'
)
SELECT COUNT(*)                                                          AS inpatient_stays,
       SUM(julianday(next_admit) - julianday(stop_ts) <= 30)             AS readmitted_30d,
       ROUND(100.0 * SUM(julianday(next_admit) - julianday(stop_ts) <= 30) / COUNT(*), 1) AS readmission_rate_pct
FROM stays;

-- Q9. Out-of-pocket exposure by age band (age at the encounter)
-- name: q09_oop_by_age
WITH e AS (
    SELECT enc.*, CAST((julianday(enc.start_ts) - julianday(p.birthdate)) / 365.25 AS INT) AS age
    FROM enc JOIN patients p ON p.id = enc.patient
)
SELECT CASE WHEN age < 18 THEN '0-17' WHEN age < 35 THEN '18-34' WHEN age < 50 THEN '35-49'
            WHEN age < 65 THEN '50-64' ELSE '65+' END AS age_band,
       COUNT(DISTINCT patient)                        AS patients,
       COUNT(*)                                       AS encounters,
       ROUND(SUM(total_claim_cost) / COUNT(DISTINCT patient)) AS cost_per_patient,
       ROUND(SUM(patient_paid) / COUNT(DISTINCT patient))     AS oop_per_patient,
       ROUND(100.0 * SUM(patient_paid) / SUM(total_claim_cost), 1) AS pct_paid_by_patient
FROM e GROUP BY age_band ORDER BY age_band;

-- Q10. Chronic disease cost uplift: patients with vs without type 2 diabetes / hypertension
-- (prediabetes is deliberately excluded). This is a comparison, not proof of cause: these patients are also older.
-- name: q10_chronic_uplift
WITH per_patient AS (
    SELECT patient, SUM(cost) AS cost FROM (
        SELECT patient, total_claim_cost AS cost FROM enc
        UNION ALL SELECT patient, totalcost FROM meds
    ) GROUP BY patient
),
flags AS (
    SELECT pp.patient, pp.cost,
           EXISTS (SELECT 1 FROM conditions c WHERE c.patient = pp.patient AND c.description LIKE 'Diabetes mellitus type 2%') AS has_diabetes,
           EXISTS (SELECT 1 FROM conditions c WHERE c.patient = pp.patient AND c.description LIKE 'Essential hypertension%') AS has_hypertension
    FROM per_patient pp
)
SELECT 'Diabetes' AS condition, has_diabetes AS has_condition, COUNT(*) AS patients,
       ROUND(AVG(cost)) AS avg_cost_10yr FROM flags GROUP BY has_diabetes
UNION ALL
SELECT 'Hypertension', has_hypertension, COUNT(*), ROUND(AVG(cost)) FROM flags GROUP BY has_hypertension;

-- Q11. The coverage gap: insurers cover visits far better than prescriptions
-- name: q11_coverage_gap
SELECT 'Encounters (visits, procedures)' AS cost_type,
       ROUND(SUM(total_claim_cost)) AS billed,
       ROUND(SUM(payer_coverage))   AS paid_by_insurer,
       ROUND(100.0 * SUM(payer_coverage) / SUM(total_claim_cost), 1) AS pct_covered
FROM enc
UNION ALL
SELECT 'Medications', ROUND(SUM(totalcost)), ROUND(SUM(payer_coverage)),
       ROUND(100.0 * SUM(payer_coverage) / SUM(totalcost), 1)
FROM meds;

-- Q12. Medication coverage by payer (insured patients only)
-- name: q12_med_coverage_by_payer
SELECT payer_name,
       COUNT(DISTINCT patient)                                 AS patients_with_rx,
       ROUND(SUM(totalcost))                                   AS medication_cost,
       ROUND(100.0 * SUM(payer_coverage) / SUM(totalcost), 1)  AS pct_covered,
       ROUND(SUM(patient_paid) / COUNT(DISTINCT patient))      AS patient_paid_per_patient
FROM meds
WHERE payer_name <> 'NO_INSURANCE'
GROUP BY payer_name
ORDER BY pct_covered;
