-- ============================================================================
-- VITAL SIGNS HISTORY TABLE
-- ============================================================================
-- Description: Historical vital signs measurements for baseline analysis
-- Partition Strategy: Partitioned by measurement month for time-series queries
-- Retention: 7 years (HIPAA compliance)
-- Use Case: Provides baseline vitals for comparison with real-time alerts
-- ============================================================================

CREATE TABLE IF NOT EXISTS ehr.vital_signs_history (
    vital_sign_id STRING NOT NULL COMMENT 'Unique vital sign measurement identifier',
    patient_id STRING NOT NULL COMMENT 'Reference to patient_demographics.patient_id',
    mrn STRING NOT NULL COMMENT 'Medical Record Number',
    encounter_id STRING COMMENT 'Reference to encounters.encounter_id',
    
    -- Measurement Details
    measurement_date TIMESTAMP COMMENT 'Date and time of measurement',
    vital_type STRING COMMENT 'Type of vital sign (heart_rate, blood_pressure, etc.)',
    value DOUBLE COMMENT 'Numeric value of the measurement',
    unit STRING COMMENT 'Unit of measurement',
    status STRING COMMENT 'Status: normal, low, high, critical',
    
    -- Context
    measured_by STRING COMMENT 'Healthcare provider who took measurement',
    location STRING COMMENT 'Location where measured (ICU, ER, room, etc.)',
    device_id STRING COMMENT 'Device identifier if automated',
    
    -- Additional Information
    notes STRING COMMENT 'Clinical notes about the measurement',
    
    -- Audit Fields
    created_date TIMESTAMP COMMENT 'Record creation timestamp'
)
USING iceberg
PARTITIONED BY (months(measurement_date))
TBLPROPERTIES (
    'format-version' = '2',
    'write.parquet.compression-codec' = 'snappy',
    'write.metadata.compression-codec' = 'gzip',
    'commit.retry.num-retries' = '3',
    'write.distribution-mode' = 'hash',
    'write.target-file-size-bytes' = '536870912'
)
COMMENT 'Historical vital signs measurements';

-- ============================================================================
-- INDEXES
-- ============================================================================

-- Patient vitals lookup
CREATE INDEX IF NOT EXISTS idx_vitals_patient 
ON ehr.vital_signs_history(patient_id, measurement_date);

-- Vital type and date
CREATE INDEX IF NOT EXISTS idx_vitals_type_date 
ON ehr.vital_signs_history(vital_type, measurement_date);

-- Encounter vitals
CREATE INDEX IF NOT EXISTS idx_vitals_encounter 
ON ehr.vital_signs_history(encounter_id, measurement_date);

-- Critical vitals
CREATE INDEX IF NOT EXISTS idx_vitals_status 
ON ehr.vital_signs_history(status, measurement_date);

-- ============================================================================
-- SAMPLE DATA INSERT
-- ============================================================================

-- Example: Insert vital signs for a patient
-- INSERT INTO ehr.vital_signs_history VALUES
-- ('VS-001', 'PAT-001', 'MRN123456', 'ENC-2026-001', 
--  TIMESTAMP '2026-04-26 08:45:00', 'heart_rate', 78.0, 'bpm', 'normal',
--  'Nurse Johnson', 'ICU-A', 'MONITOR-ICU-001', NULL, CURRENT_TIMESTAMP),
-- ('VS-002', 'PAT-001', 'MRN123456', 'ENC-2026-001',
--  TIMESTAMP '2026-04-26 08:45:00', 'blood_pressure_systolic', 118.0, 'mmHg', 'normal',
--  'Nurse Johnson', 'ICU-A', 'MONITOR-ICU-001', NULL, CURRENT_TIMESTAMP),
-- ('VS-003', 'PAT-001', 'MRN123456', 'ENC-2026-001',
--  TIMESTAMP '2026-04-26 08:45:00', 'blood_pressure_diastolic', 76.0, 'mmHg', 'normal',
--  'Nurse Johnson', 'ICU-A', 'MONITOR-ICU-001', NULL, CURRENT_TIMESTAMP),
-- ('VS-004', 'PAT-001', 'MRN123456', 'ENC-2026-001',
--  TIMESTAMP '2026-04-26 08:45:00', 'oxygen_saturation', 97.0, '%', 'normal',
--  'Nurse Johnson', 'ICU-A', 'MONITOR-ICU-001', NULL, CURRENT_TIMESTAMP),
-- ('VS-005', 'PAT-001', 'MRN123456', 'ENC-2026-001',
--  TIMESTAMP '2026-04-26 08:45:00', 'temperature', 37.1, 'C', 'normal',
--  'Nurse Johnson', 'ICU-A', 'TEMP-001', NULL, CURRENT_TIMESTAMP),
-- ('VS-006', 'PAT-001', 'MRN123456', 'ENC-2026-001',
--  TIMESTAMP '2026-04-26 08:45:00', 'respiratory_rate', 16.0, 'breaths/min', 'normal',
--  'Nurse Johnson', 'ICU-A', 'MONITOR-ICU-001', NULL, CURRENT_TIMESTAMP);

-- ============================================================================
-- COMMON QUERIES
-- ============================================================================

-- Query 1: Get patient's vital signs baseline (last 24 hours)
-- SELECT 
--     vital_type,
--     AVG(value) as avg_value,
--     MIN(value) as min_value,
--     MAX(value) as max_value,
--     STDDEV(value) as stddev_value,
--     COUNT(*) as measurement_count,
--     unit
-- FROM ehr.vital_signs_history
-- WHERE patient_id = ?
--   AND measurement_date >= CURRENT_TIMESTAMP - INTERVAL 24 HOURS
-- GROUP BY vital_type, unit
-- ORDER BY vital_type;

-- Query 2: Get recent vitals for patient (last 10 measurements per type)
-- WITH ranked_vitals AS (
--     SELECT 
--         vital_type,
--         value,
--         unit,
--         status,
--         measurement_date,
--         ROW_NUMBER() OVER (PARTITION BY vital_type ORDER BY measurement_date DESC) as rn
--     FROM ehr.vital_signs_history
--     WHERE patient_id = ?
-- )
-- SELECT vital_type, value, unit, status, measurement_date
-- FROM ranked_vitals
-- WHERE rn <= 10
-- ORDER BY vital_type, measurement_date DESC;

-- Query 3: Detect vital sign trends (increasing/decreasing)
-- SELECT 
--     vital_type,
--     measurement_date,
--     value,
--     LAG(value, 1) OVER (PARTITION BY vital_type ORDER BY measurement_date) as prev_value,
--     value - LAG(value, 1) OVER (PARTITION BY vital_type ORDER BY measurement_date) as change,
--     CASE 
--         WHEN value > LAG(value, 1) OVER (PARTITION BY vital_type ORDER BY measurement_date) THEN 'increasing'
--         WHEN value < LAG(value, 1) OVER (PARTITION BY vital_type ORDER BY measurement_date) THEN 'decreasing'
--         ELSE 'stable'
--     END as trend
-- FROM ehr.vital_signs_history
-- WHERE patient_id = ?
--   AND measurement_date >= CURRENT_TIMESTAMP - INTERVAL 6 HOURS
-- ORDER BY vital_type, measurement_date DESC;

-- Query 4: Get comprehensive patient vitals context for alert
-- SELECT 
--     -- Current encounter
--     e.encounter_id,
--     e.admission_date,
--     e.primary_diagnosis_description,
--     
--     -- Vital signs baseline (last 24 hours)
--     AVG(CASE WHEN vs.vital_type = 'heart_rate' THEN vs.value END) as avg_heart_rate,
--     MIN(CASE WHEN vs.vital_type = 'heart_rate' THEN vs.value END) as min_heart_rate,
--     MAX(CASE WHEN vs.vital_type = 'heart_rate' THEN vs.value END) as max_heart_rate,
--     
--     AVG(CASE WHEN vs.vital_type = 'oxygen_saturation' THEN vs.value END) as avg_o2_sat,
--     MIN(CASE WHEN vs.vital_type = 'oxygen_saturation' THEN vs.value END) as min_o2_sat,
--     
--     AVG(CASE WHEN vs.vital_type = 'blood_pressure_systolic' THEN vs.value END) as avg_bp_systolic,
--     MAX(CASE WHEN vs.vital_type = 'blood_pressure_systolic' THEN vs.value END) as max_bp_systolic,
--     
--     AVG(CASE WHEN vs.vital_type = 'temperature' THEN vs.value END) as avg_temperature,
--     
--     AVG(CASE WHEN vs.vital_type = 'respiratory_rate' THEN vs.value END) as avg_resp_rate
--     
-- FROM ehr.encounters e
-- LEFT JOIN ehr.vital_signs_history vs 
--     ON e.patient_id = vs.patient_id 
--     AND vs.measurement_date >= CURRENT_TIMESTAMP - INTERVAL 24 HOURS
-- WHERE e.patient_id = ?
--   AND e.discharge_date IS NULL
-- GROUP BY e.encounter_id, e.admission_date, e.primary_diagnosis_description;

-- Query 5: Identify abnormal vital patterns
-- SELECT 
--     patient_id,
--     vital_type,
--     COUNT(*) as abnormal_count,
--     MIN(measurement_date) as first_abnormal,
--     MAX(measurement_date) as last_abnormal
-- FROM ehr.vital_signs_history
-- WHERE status IN ('high', 'low', 'critical')
--   AND measurement_date >= CURRENT_TIMESTAMP - INTERVAL 24 HOURS
-- GROUP BY patient_id, vital_type
-- HAVING COUNT(*) >= 3
-- ORDER BY abnormal_count DESC;

-- ============================================================================
-- DATA MIGRATION FROM KAFKA
-- ============================================================================

-- Example: Migrate real-time vitals to historical table
-- This would typically be done via a Flink SQL job or batch process

-- INSERT INTO ehr.vital_signs_history
-- SELECT 
--     CONCAT('VS-', UUID()) as vital_sign_id,
--     patientId as patient_id,
--     patientId as mrn,  -- Assuming MRN = patientId for this example
--     encounterId as encounter_id,
--     CAST(timestamp AS TIMESTAMP) as measurement_date,
--     'heart_rate' as vital_type,
--     criticalVitals.heartRate.value as value,
--     criticalVitals.heartRate.unit as unit,
--     criticalVitals.heartRate.status as status,
--     NULL as measured_by,
--     CONCAT(location.unit, '-', location.room) as location,
--     deviceId as device_id,
--     NULL as notes,
--     CURRENT_TIMESTAMP as created_date
-- FROM kafka_critical_vitals_table
-- WHERE criticalVitals.heartRate.value IS NOT NULL;

-- ============================================================================
-- MAINTENANCE
-- ============================================================================

-- Optimize table (compact small files)
-- CALL system.rewrite_data_files('ehr.vital_signs_history');

-- Expire old snapshots (keep last 7 days)
-- CALL system.expire_snapshots('ehr.vital_signs_history', TIMESTAMP '2026-04-21 00:00:00');

-- Remove old data (beyond retention period)
-- DELETE FROM ehr.vital_signs_history
-- WHERE measurement_date < CURRENT_TIMESTAMP - INTERVAL 7 YEARS;

-- Table statistics
-- SELECT 
--     COUNT(*) as total_records,
--     COUNT(DISTINCT patient_id) as unique_patients,
--     COUNT(DISTINCT vital_type) as vital_types,
--     MIN(measurement_date) as earliest_measurement,
--     MAX(measurement_date) as latest_measurement
-- FROM ehr.vital_signs_history;

-- Made with Bob
