-- 02_data_quality.sql
-- Run these before any analysis. Each check returns one row, and a non-zero "issues" means look closer.

-- DQ1. Duplicate encounter IDs
-- name: dq1_duplicate_encounters
SELECT COUNT(*) AS issues
FROM (SELECT id FROM encounters GROUP BY id HAVING COUNT(*) > 1);

-- DQ2. Encounters with negative cost, or payer paying more than the claim
-- name: dq2_cost_logic
SELECT SUM(total_claim_cost < 0)              AS negative_cost,
       SUM(payer_coverage > total_claim_cost) AS payer_over_claim
FROM encounters;

-- DQ3. Orphan records: medications or conditions pointing to an encounter that does not exist
-- name: dq3_orphans
SELECT (SELECT COUNT(*) FROM medications m LEFT JOIN encounters e ON e.id = m.encounter WHERE e.id IS NULL) AS orphan_medications,
       (SELECT COUNT(*) FROM conditions  c LEFT JOIN encounters e ON e.id = c.encounter WHERE e.id IS NULL) AS orphan_conditions;

-- DQ4. Coverage of history by year: Synthea records full detail for roughly the last 10 years only
-- name: dq4_encounters_by_year
SELECT substr(start_ts, 1, 4) AS year, COUNT(*) AS encounters
FROM encounters
GROUP BY year
ORDER BY year DESC
LIMIT 14;

-- DQ5. Suspicious medication records: acute, one-off drugs that never stop and keep dispensing.
-- Alteplase is a single-dose clot-busting injection given in hospital, so more than 1 dispense is not clinically plausible.
-- name: dq5_open_ended_acute_drugs
SELECT description,
       COUNT(*)                        AS prescriptions,
       SUM(stop_ts IS NULL)            AS never_stopped,
       MAX(dispenses)                  AS max_dispenses,
       ROUND(SUM(totalcost), 0)        AS total_cost
FROM medications
WHERE lower(description) LIKE 'alteplase%'
GROUP BY description;

-- Fix: a cleaned medication view that caps alteplase at one dispense.
-- Every analysis query below uses medications_clean, never the raw table.
DROP VIEW IF EXISTS medications_clean;
CREATE VIEW medications_clean AS
SELECT start_ts, stop_ts, patient, payer, encounter, code, description, base_cost,
       CASE WHEN lower(description) LIKE 'alteplase%' AND dispenses > 1 THEN 1 ELSE dispenses END AS dispenses,
       CASE WHEN lower(description) LIKE 'alteplase%' AND dispenses > 1 THEN base_cost ELSE totalcost END AS totalcost,
       CASE WHEN lower(description) LIKE 'alteplase%' AND dispenses > 1
            THEN MIN(payer_coverage, base_cost) ELSE payer_coverage END AS payer_coverage,
       reasoncode, reasondescription
FROM medications;
