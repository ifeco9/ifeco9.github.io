-- 01_schema.sql
-- Star-like schema for the Synthea synthetic EHR extract.
-- Patients, payers and organizations are dimensions; encounters,
-- medications, conditions and procedures are facts linked by PATIENT / ENCOUNTER.
-- Personal-looking fields (SSN, names, address) are dropped on load even though the data is synthetic.

DROP TABLE IF EXISTS patients;
CREATE TABLE patients (
    id                  TEXT PRIMARY KEY,
    birthdate           DATE NOT NULL,
    deathdate           DATE,
    marital             TEXT,
    race                TEXT,
    ethnicity           TEXT,
    gender              TEXT,
    county              TEXT,
    healthcare_expenses REAL,   -- lifetime cost paid by the patient (Synthea field)
    healthcare_coverage REAL,   -- lifetime cost paid by payers (Synthea field)
    income              INTEGER
);

DROP TABLE IF EXISTS payers;
CREATE TABLE payers (
    id        TEXT PRIMARY KEY,
    name      TEXT NOT NULL,
    ownership TEXT
);

DROP TABLE IF EXISTS organizations;
CREATE TABLE organizations (
    id   TEXT PRIMARY KEY,
    name TEXT,
    city TEXT
);

DROP TABLE IF EXISTS encounters;
CREATE TABLE encounters (
    id                  TEXT PRIMARY KEY,
    start_ts            TEXT NOT NULL,
    stop_ts             TEXT,
    patient             TEXT REFERENCES patients(id),
    organization        TEXT REFERENCES organizations(id),
    payer               TEXT REFERENCES payers(id),
    encounterclass      TEXT,
    code                TEXT,
    description         TEXT,
    base_encounter_cost REAL,
    total_claim_cost    REAL,
    payer_coverage      REAL,
    reasoncode          TEXT,
    reasondescription   TEXT
);

DROP TABLE IF EXISTS medications;
CREATE TABLE medications (
    start_ts          TEXT,
    stop_ts           TEXT,
    patient           TEXT REFERENCES patients(id),
    payer             TEXT REFERENCES payers(id),
    encounter         TEXT REFERENCES encounters(id),
    code              TEXT,
    description       TEXT,
    base_cost         REAL,
    payer_coverage    REAL,
    dispenses         INTEGER,
    totalcost         REAL,
    reasoncode        TEXT,
    reasondescription TEXT
);

DROP TABLE IF EXISTS conditions;
CREATE TABLE conditions (
    start_date  DATE,
    stop_date   DATE,
    patient     TEXT REFERENCES patients(id),
    encounter   TEXT REFERENCES encounters(id),
    code        TEXT,
    description TEXT
);

DROP TABLE IF EXISTS procedures;
CREATE TABLE procedures (
    start_ts          TEXT,
    stop_ts           TEXT,
    patient           TEXT REFERENCES patients(id),
    encounter         TEXT REFERENCES encounters(id),
    code              TEXT,
    description       TEXT,
    base_cost         REAL,
    reasoncode        TEXT,
    reasondescription TEXT
);

CREATE INDEX ix_enc_patient ON encounters(patient);
CREATE INDEX ix_enc_payer   ON encounters(payer);
CREATE INDEX ix_med_patient ON medications(patient);
CREATE INDEX ix_med_enc     ON medications(encounter);
CREATE INDEX ix_cond_patient ON conditions(patient);
CREATE INDEX ix_proc_enc    ON procedures(encounter);
