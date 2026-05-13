-- ============================================================================
-- PATIENT DEMOGRAPHICS TABLE
-- ============================================================================
-- Description: Core patient demographic and contact information
-- Partition Strategy: Partitioned by birth year for efficient queries
-- Retention: 7 years (HIPAA compliance)
-- ============================================================================

CREATE TABLE IF NOT EXISTS ehr.patient_demographics (
    patient_id STRING NOT NULL COMMENT 'Unique internal patient identifier',
    mrn STRING NOT NULL COMMENT 'Medical Record Number - primary patient identifier',
    first_name STRING COMMENT 'Patient first name',
    last_name STRING COMMENT 'Patient last name',
    date_of_birth DATE COMMENT 'Patient date of birth',
    age INT COMMENT 'Current age in years',
    gender STRING COMMENT 'Patient gender (M/F/Other/Unknown)',
    race STRING COMMENT 'Patient race',
    ethnicity STRING COMMENT 'Patient ethnicity',
    marital_status STRING COMMENT 'Marital status',
    primary_language STRING COMMENT 'Primary language spoken',
    
    -- Address Information
    address_line1 STRING COMMENT 'Primary address line 1',
    address_line2 STRING COMMENT 'Primary address line 2',
    city STRING COMMENT 'City',
    state STRING COMMENT 'State/Province',
    zip_code STRING COMMENT 'Postal/ZIP code',
    country STRING COMMENT 'Country',
    
    -- Contact Information
    phone_home STRING COMMENT 'Home phone number',
    phone_mobile STRING COMMENT 'Mobile phone number',
    email STRING COMMENT 'Email address',
    
    -- Emergency Contact
    emergency_contact_name STRING COMMENT 'Emergency contact full name',
    emergency_contact_phone STRING COMMENT 'Emergency contact phone',
    emergency_contact_relationship STRING COMMENT 'Relationship to patient',
    
    -- Insurance Information
    insurance_provider STRING COMMENT 'Primary insurance provider',
    insurance_policy_number STRING COMMENT 'Insurance policy number',
    insurance_group_number STRING COMMENT 'Insurance group number',
    
    -- Care Team
    primary_care_physician STRING COMMENT 'Primary care physician name',
    
    -- Audit Fields
    created_date TIMESTAMP COMMENT 'Record creation timestamp',
    updated_date TIMESTAMP COMMENT 'Last update timestamp',
    is_active BOOLEAN COMMENT 'Active patient flag'
)
USING iceberg
PARTITIONED BY (years(date_of_birth))
TBLPROPERTIES (
    'format-version' = '2',
    'write.parquet.compression-codec' = 'snappy',
    'write.metadata.compression-codec' = 'gzip',
    'commit.retry.num-retries' = '3',
    'write.distribution-mode' = 'hash',
    'write.target-file-size-bytes' = '536870912'
)
COMMENT 'Patient demographics and contact information';

-- ============================================================================
-- INDEXES
-- ============================================================================

-- Primary lookup index on MRN
CREATE INDEX IF NOT EXISTS idx_patient_mrn 
ON ehr.patient_demographics(mrn);

-- Name search index
CREATE INDEX IF NOT EXISTS idx_patient_name 
ON ehr.patient_demographics(last_name, first_name);

-- Active patients index
CREATE INDEX IF NOT EXISTS idx_patient_active 
ON ehr.patient_demographics(is_active, updated_date);

-- ============================================================================
-- SAMPLE DATA INSERT
-- ============================================================================

-- Example: Insert sample patient record
-- INSERT INTO ehr.patient_demographics VALUES (
--     'PAT-001',
--     'MRN123456',
--     'John',
--     'Doe',
--     DATE '1975-06-15',
--     48,
--     'M',
--     'Caucasian',
--     'Non-Hispanic',
--     'Married',
--     'English',
--     '123 Main Street',
--     'Apt 4B',
--     'New York',
--     'NY',
--     '10001',
--     'USA',
--     '212-555-0100',
--     '917-555-0100',
--     'john.doe@email.com',
--     'Jane Doe',
--     '917-555-0101',
--     'Spouse',
--     'Blue Cross Blue Shield',
--     'BCBS-123456789',
--     'GRP-001',
--     'Dr. Sarah Smith',
--     CURRENT_TIMESTAMP,
--     CURRENT_TIMESTAMP,
--     true
-- );

-- ============================================================================
-- COMMON QUERIES
-- ============================================================================

-- Query 1: Find patient by MRN
-- SELECT * FROM ehr.patient_demographics WHERE mrn = 'MRN123456';

-- Query 2: Find active patients by name
-- SELECT patient_id, mrn, first_name, last_name, date_of_birth, age
-- FROM ehr.patient_demographics
-- WHERE last_name LIKE 'Doe%' AND is_active = true;

-- Query 3: Get patient demographics for ICU admission
-- SELECT 
--     pd.patient_id,
--     pd.mrn,
--     pd.first_name,
--     pd.last_name,
--     pd.age,
--     pd.gender,
--     pd.primary_care_physician,
--     pd.emergency_contact_name,
--     pd.emergency_contact_phone
-- FROM ehr.patient_demographics pd
-- WHERE pd.patient_id = ?;

-- ============================================================================
-- MAINTENANCE
-- ============================================================================

-- Optimize table (compact small files)
-- CALL system.rewrite_data_files('ehr.patient_demographics');

-- Expire old snapshots (keep last 7 days)
-- CALL system.expire_snapshots('ehr.patient_demographics', TIMESTAMP '2026-04-21 00:00:00');

-- Show table statistics
-- SELECT * FROM ehr.patient_demographics.snapshots;

-- Made with Bob
