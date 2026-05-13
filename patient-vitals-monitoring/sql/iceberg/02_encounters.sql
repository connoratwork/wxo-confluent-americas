-- ============================================================================
-- ENCOUNTERS TABLE (Hospital Visits, Admissions)
-- ============================================================================
-- Description: Patient encounters including ICU admissions, ER visits, outpatient
-- Partition Strategy: Partitioned by admission month for time-based queries
-- Retention: 7 years (HIPAA compliance)
-- ============================================================================

CREATE TABLE IF NOT EXISTS ehr.encounters (
    encounter_id STRING NOT NULL COMMENT 'Unique encounter identifier',
    patient_id STRING NOT NULL COMMENT 'Reference to patient_demographics.patient_id',
    mrn STRING NOT NULL COMMENT 'Medical Record Number',
    
    -- Encounter Details
    encounter_type STRING COMMENT 'Type: inpatient, outpatient, emergency, icu',
    admission_date TIMESTAMP COMMENT 'Date and time of admission',
    discharge_date TIMESTAMP COMMENT 'Date and time of discharge (NULL if active)',
    length_of_stay_days INT COMMENT 'Calculated length of stay in days',
    
    -- Admission/Discharge Information
    admission_source STRING COMMENT 'Source of admission (ER, transfer, direct)',
    discharge_disposition STRING COMMENT 'Discharge disposition (home, transfer, deceased)',
    
    -- Facility Information
    facility_name STRING COMMENT 'Hospital/facility name',
    department STRING COMMENT 'Department (ICU, ER, Surgery, etc.)',
    
    -- Care Team
    attending_physician STRING COMMENT 'Attending physician name',
    
    -- Diagnosis Information
    primary_diagnosis_code STRING COMMENT 'ICD-10 code for primary diagnosis',
    primary_diagnosis_description STRING COMMENT 'Primary diagnosis description',
    secondary_diagnoses ARRAY<STRUCT<code: STRING, description: STRING>> COMMENT 'Secondary diagnoses',
    
    -- Procedures
    procedures ARRAY<STRUCT<code: STRING, description: STRING, date: TIMESTAMP>> COMMENT 'Procedures performed',
    
    -- Clinical Information
    chief_complaint STRING COMMENT 'Chief complaint on admission',
    admission_reason STRING COMMENT 'Reason for admission',
    discharge_summary STRING COMMENT 'Discharge summary text',
    
    -- Financial Information
    total_charges DECIMAL(10,2) COMMENT 'Total charges for encounter',
    insurance_paid DECIMAL(10,2) COMMENT 'Amount paid by insurance',
    patient_paid DECIMAL(10,2) COMMENT 'Amount paid by patient',
    
    -- Audit Fields
    created_date TIMESTAMP COMMENT 'Record creation timestamp',
    updated_date TIMESTAMP COMMENT 'Last update timestamp'
)
USING iceberg
PARTITIONED BY (months(admission_date))
TBLPROPERTIES (
    'format-version' = '2',
    'write.parquet.compression-codec' = 'snappy',
    'write.metadata.compression-codec' = 'gzip',
    'commit.retry.num-retries' = '3',
    'write.distribution-mode' = 'hash',
    'write.target-file-size-bytes' = '536870912'
)
COMMENT 'Patient encounters and hospital admissions';

-- ============================================================================
-- INDEXES
-- ============================================================================

-- Patient encounters lookup
CREATE INDEX IF NOT EXISTS idx_encounters_patient 
ON ehr.encounters(patient_id, admission_date);

-- Active encounters (no discharge date)
CREATE INDEX IF NOT EXISTS idx_encounters_active 
ON ehr.encounters(discharge_date, encounter_type);

-- Encounter type and date
CREATE INDEX IF NOT EXISTS idx_encounters_type_date 
ON ehr.encounters(encounter_type, admission_date);

-- MRN lookup
CREATE INDEX IF NOT EXISTS idx_encounters_mrn 
ON ehr.encounters(mrn, admission_date);

-- ============================================================================
-- SAMPLE DATA INSERT
-- ============================================================================

-- Example: Insert ICU admission
-- INSERT INTO ehr.encounters VALUES (
--     'ENC-2026-001',
--     'PAT-001',
--     'MRN123456',
--     'icu',
--     TIMESTAMP '2026-04-26 08:30:00',
--     NULL,  -- Still admitted
--     NULL,
--     'emergency',
--     NULL,
--     'Memorial Hospital',
--     'ICU-A',
--     'Dr. Michael Chen',
--     'I21.0',
--     'ST elevation myocardial infarction',
--     ARRAY(
--         STRUCT('I50.9', 'Heart failure, unspecified'),
--         STRUCT('E11.9', 'Type 2 diabetes mellitus')
--     ),
--     ARRAY(
--         STRUCT('92928', 'Percutaneous coronary intervention', TIMESTAMP '2026-04-26 10:00:00')
--     ),
--     'Chest pain',
--     'Acute myocardial infarction',
--     NULL,
--     125000.00,
--     100000.00,
--     5000.00,
--     CURRENT_TIMESTAMP,
--     CURRENT_TIMESTAMP
-- );

-- ============================================================================
-- COMMON QUERIES
-- ============================================================================

-- Query 1: Get current ICU admissions
-- SELECT 
--     e.encounter_id,
--     e.patient_id,
--     e.mrn,
--     e.admission_date,
--     e.department,
--     e.primary_diagnosis_description,
--     e.attending_physician,
--     DATEDIFF(CURRENT_DATE, DATE(e.admission_date)) as days_admitted
-- FROM ehr.encounters e
-- WHERE e.encounter_type = 'icu'
--   AND e.discharge_date IS NULL
-- ORDER BY e.admission_date DESC;

-- Query 2: Get patient's current encounter
-- SELECT 
--     e.encounter_id,
--     e.encounter_type,
--     e.admission_date,
--     e.department,
--     e.primary_diagnosis_description,
--     e.attending_physician,
--     e.admission_reason
-- FROM ehr.encounters e
-- WHERE e.patient_id = ?
--   AND e.discharge_date IS NULL
-- ORDER BY e.admission_date DESC
-- LIMIT 1;

-- Query 3: Get encounter history for patient
-- SELECT 
--     e.encounter_id,
--     e.encounter_type,
--     e.admission_date,
--     e.discharge_date,
--     e.length_of_stay_days,
--     e.primary_diagnosis_description,
--     e.discharge_disposition
-- FROM ehr.encounters e
-- WHERE e.patient_id = ?
-- ORDER BY e.admission_date DESC
-- LIMIT 10;

-- Query 4: ICU statistics for date range
-- SELECT 
--     DATE(admission_date) as admission_day,
--     COUNT(*) as total_admissions,
--     COUNT(CASE WHEN discharge_date IS NULL THEN 1 END) as current_patients,
--     AVG(length_of_stay_days) as avg_los
-- FROM ehr.encounters
-- WHERE encounter_type = 'icu'
--   AND admission_date >= TIMESTAMP '2026-04-01 00:00:00'
-- GROUP BY DATE(admission_date)
-- ORDER BY admission_day DESC;

-- ============================================================================
-- MAINTENANCE
-- ============================================================================

-- Update length of stay for active encounters
-- UPDATE ehr.encounters
-- SET length_of_stay_days = DATEDIFF(CURRENT_DATE, DATE(admission_date))
-- WHERE discharge_date IS NULL;

-- Optimize table
-- CALL system.rewrite_data_files('ehr.encounters');

-- Expire old snapshots
-- CALL system.expire_snapshots('ehr.encounters', TIMESTAMP '2026-04-21 00:00:00');

-- Made with Bob
