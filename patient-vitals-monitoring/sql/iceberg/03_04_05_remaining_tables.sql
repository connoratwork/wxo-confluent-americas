-- ============================================================================
-- DIAGNOSES TABLE
-- ============================================================================

CREATE TABLE IF NOT EXISTS ehr.diagnoses (
    diagnosis_id STRING NOT NULL COMMENT 'Unique diagnosis identifier',
    patient_id STRING NOT NULL COMMENT 'Reference to patient_demographics.patient_id',
    mrn STRING NOT NULL COMMENT 'Medical Record Number',
    encounter_id STRING COMMENT 'Reference to encounters.encounter_id',
    diagnosis_code STRING COMMENT 'ICD-10 diagnosis code',
    diagnosis_description STRING COMMENT 'Diagnosis description',
    diagnosis_type STRING COMMENT 'Type: primary, secondary, chronic',
    diagnosis_date DATE COMMENT 'Date of diagnosis',
    diagnosed_by STRING COMMENT 'Diagnosing physician',
    status STRING COMMENT 'Status: active, resolved, chronic',
    severity STRING COMMENT 'Severity: mild, moderate, severe',
    onset_date DATE COMMENT 'Date of symptom onset',
    resolution_date DATE COMMENT 'Date of resolution',
    notes STRING COMMENT 'Clinical notes',
    created_date TIMESTAMP COMMENT 'Record creation timestamp',
    updated_date TIMESTAMP COMMENT 'Last update timestamp'
)
USING iceberg
PARTITIONED BY (years(diagnosis_date))
TBLPROPERTIES (
    'format-version' = '2',
    'write.parquet.compression-codec' = 'snappy'
)
COMMENT 'Patient diagnoses';

CREATE INDEX IF NOT EXISTS idx_diagnoses_patient ON ehr.diagnoses(patient_id, diagnosis_date);
CREATE INDEX IF NOT EXISTS idx_diagnoses_status ON ehr.diagnoses(status, diagnosis_date);

-- ============================================================================
-- MEDICATIONS TABLE
-- ============================================================================

CREATE TABLE IF NOT EXISTS ehr.medications (
    medication_id STRING NOT NULL COMMENT 'Unique medication identifier',
    patient_id STRING NOT NULL COMMENT 'Reference to patient_demographics.patient_id',
    mrn STRING NOT NULL COMMENT 'Medical Record Number',
    encounter_id STRING COMMENT 'Reference to encounters.encounter_id',
    medication_name STRING COMMENT 'Brand name of medication',
    generic_name STRING COMMENT 'Generic name',
    medication_code STRING COMMENT 'NDC or RxNorm code',
    dosage STRING COMMENT 'Dosage amount',
    dosage_unit STRING COMMENT 'Dosage unit',
    route STRING COMMENT 'Route: oral, IV, IM, etc.',
    frequency STRING COMMENT 'Frequency of administration',
    start_date DATE COMMENT 'Start date',
    end_date DATE COMMENT 'End date',
    prescribed_by STRING COMMENT 'Prescribing physician',
    pharmacy STRING COMMENT 'Dispensing pharmacy',
    refills_remaining INT COMMENT 'Number of refills remaining',
    indication STRING COMMENT 'Reason for medication',
    status STRING COMMENT 'Status: active, discontinued, completed',
    discontinuation_reason STRING COMMENT 'Reason for discontinuation',
    adverse_reactions ARRAY<STRING> COMMENT 'List of adverse reactions',
    created_date TIMESTAMP COMMENT 'Record creation timestamp',
    updated_date TIMESTAMP COMMENT 'Last update timestamp'
)
USING iceberg
PARTITIONED BY (years(start_date))
TBLPROPERTIES (
    'format-version' = '2',
    'write.parquet.compression-codec' = 'snappy'
)
COMMENT 'Patient medications';

CREATE INDEX IF NOT EXISTS idx_medications_patient ON ehr.medications(patient_id, start_date);
CREATE INDEX IF NOT EXISTS idx_medications_status ON ehr.medications(status, patient_id);

-- ============================================================================
-- ALLERGIES TABLE
-- ============================================================================

CREATE TABLE IF NOT EXISTS ehr.allergies (
    allergy_id STRING NOT NULL COMMENT 'Unique allergy identifier',
    patient_id STRING NOT NULL COMMENT 'Reference to patient_demographics.patient_id',
    mrn STRING NOT NULL COMMENT 'Medical Record Number',
    allergen STRING COMMENT 'Allergen name',
    allergen_type STRING COMMENT 'Type: medication, food, environmental',
    reaction STRING COMMENT 'Reaction description',
    severity STRING COMMENT 'Severity: mild, moderate, severe, life-threatening',
    onset_date DATE COMMENT 'Date of first reaction',
    reported_by STRING COMMENT 'Who reported the allergy',
    verified_by STRING COMMENT 'Healthcare provider who verified',
    status STRING COMMENT 'Status: active, inactive, resolved',
    notes STRING COMMENT 'Additional notes',
    created_date TIMESTAMP COMMENT 'Record creation timestamp',
    updated_date TIMESTAMP COMMENT 'Last update timestamp'
)
USING iceberg
PARTITIONED BY (years(onset_date))
TBLPROPERTIES (
    'format-version' = '2',
    'write.parquet.compression-codec' = 'snappy'
)
COMMENT 'Patient allergies';

CREATE INDEX IF NOT EXISTS idx_allergies_patient ON ehr.allergies(patient_id);
CREATE INDEX IF NOT EXISTS idx_allergies_status ON ehr.allergies(status, patient_id);

-- ============================================================================
-- LAB RESULTS TABLE
-- ============================================================================

CREATE TABLE IF NOT EXISTS ehr.lab_results (
    lab_result_id STRING NOT NULL COMMENT 'Unique lab result identifier',
    patient_id STRING NOT NULL COMMENT 'Reference to patient_demographics.patient_id',
    mrn STRING NOT NULL COMMENT 'Medical Record Number',
    encounter_id STRING COMMENT 'Reference to encounters.encounter_id',
    order_id STRING COMMENT 'Lab order identifier',
    test_name STRING COMMENT 'Name of the test',
    test_code STRING COMMENT 'LOINC code',
    test_category STRING COMMENT 'Category: chemistry, hematology, etc.',
    result_value STRING COMMENT 'Result value as string',
    result_numeric DOUBLE COMMENT 'Numeric result value',
    result_unit STRING COMMENT 'Unit of measurement',
    reference_range_low DOUBLE COMMENT 'Lower bound of reference range',
    reference_range_high DOUBLE COMMENT 'Upper bound of reference range',
    abnormal_flag STRING COMMENT 'Flag: normal, low, high, critical',
    result_status STRING COMMENT 'Status: final, preliminary, corrected',
    specimen_type STRING COMMENT 'Type of specimen',
    collection_date TIMESTAMP COMMENT 'Specimen collection date/time',
    result_date TIMESTAMP COMMENT 'Result date/time',
    ordered_by STRING COMMENT 'Ordering physician',
    performing_lab STRING COMMENT 'Laboratory that performed test',
    notes STRING COMMENT 'Clinical notes',
    created_date TIMESTAMP COMMENT 'Record creation timestamp'
)
USING iceberg
PARTITIONED BY (months(collection_date))
TBLPROPERTIES (
    'format-version' = '2',
    'write.parquet.compression-codec' = 'snappy'
)
COMMENT 'Laboratory test results';

CREATE INDEX IF NOT EXISTS idx_labs_patient ON ehr.lab_results(patient_id, collection_date);
CREATE INDEX IF NOT EXISTS idx_labs_abnormal ON ehr.lab_results(abnormal_flag, collection_date);

-- ============================================================================
-- PROCEDURES TABLE
-- ============================================================================

CREATE TABLE IF NOT EXISTS ehr.procedures (
    procedure_id STRING NOT NULL COMMENT 'Unique procedure identifier',
    patient_id STRING NOT NULL COMMENT 'Reference to patient_demographics.patient_id',
    mrn STRING NOT NULL COMMENT 'Medical Record Number',
    encounter_id STRING COMMENT 'Reference to encounters.encounter_id',
    procedure_code STRING COMMENT 'CPT or ICD-10-PCS code',
    procedure_description STRING COMMENT 'Procedure description',
    procedure_type STRING COMMENT 'Type of procedure',
    procedure_date TIMESTAMP COMMENT 'Date and time of procedure',
    performed_by STRING COMMENT 'Performing physician',
    assisting_staff ARRAY<STRING> COMMENT 'Assisting staff members',
    location STRING COMMENT 'Location where performed',
    duration_minutes INT COMMENT 'Duration in minutes',
    anesthesia_type STRING COMMENT 'Type of anesthesia used',
    complications ARRAY<STRING> COMMENT 'Complications encountered',
    outcome STRING COMMENT 'Procedure outcome',
    notes STRING COMMENT 'Procedure notes',
    created_date TIMESTAMP COMMENT 'Record creation timestamp',
    updated_date TIMESTAMP COMMENT 'Last update timestamp'
)
USING iceberg
PARTITIONED BY (months(procedure_date))
TBLPROPERTIES (
    'format-version' = '2',
    'write.parquet.compression-codec' = 'snappy'
)
COMMENT 'Medical procedures';

CREATE INDEX IF NOT EXISTS idx_procedures_patient ON ehr.procedures(patient_id, procedure_date);

-- ============================================================================
-- IMMUNIZATIONS TABLE
-- ============================================================================

CREATE TABLE IF NOT EXISTS ehr.immunizations (
    immunization_id STRING NOT NULL COMMENT 'Unique immunization identifier',
    patient_id STRING NOT NULL COMMENT 'Reference to patient_demographics.patient_id',
    mrn STRING NOT NULL COMMENT 'Medical Record Number',
    vaccine_name STRING COMMENT 'Vaccine name',
    vaccine_code STRING COMMENT 'CVX code',
    dose_number INT COMMENT 'Dose number in series',
    administration_date DATE COMMENT 'Date administered',
    administered_by STRING COMMENT 'Healthcare provider',
    site STRING COMMENT 'Administration site',
    route STRING COMMENT 'Route of administration',
    manufacturer STRING COMMENT 'Vaccine manufacturer',
    lot_number STRING COMMENT 'Lot number',
    expiration_date DATE COMMENT 'Expiration date',
    reaction STRING COMMENT 'Any reaction observed',
    notes STRING COMMENT 'Additional notes',
    created_date TIMESTAMP COMMENT 'Record creation timestamp'
)
USING iceberg
PARTITIONED BY (years(administration_date))
TBLPROPERTIES (
    'format-version' = '2',
    'write.parquet.compression-codec' = 'snappy'
)
COMMENT 'Patient immunizations';

CREATE INDEX IF NOT EXISTS idx_immunizations_patient ON ehr.immunizations(patient_id, administration_date);

-- ============================================================================
-- CLINICAL NOTES TABLE
-- ============================================================================

CREATE TABLE IF NOT EXISTS ehr.clinical_notes (
    note_id STRING NOT NULL COMMENT 'Unique note identifier',
    patient_id STRING NOT NULL COMMENT 'Reference to patient_demographics.patient_id',
    mrn STRING NOT NULL COMMENT 'Medical Record Number',
    encounter_id STRING COMMENT 'Reference to encounters.encounter_id',
    note_type STRING COMMENT 'Type: progress, discharge, consultation, etc.',
    note_date TIMESTAMP COMMENT 'Date and time of note',
    author STRING COMMENT 'Note author',
    author_role STRING COMMENT 'Author role/title',
    subject STRING COMMENT 'Note subject',
    note_text STRING COMMENT 'Full text of the note',
    signed BOOLEAN COMMENT 'Whether note is signed',
    signed_date TIMESTAMP COMMENT 'Date signed',
    created_date TIMESTAMP COMMENT 'Record creation timestamp',
    updated_date TIMESTAMP COMMENT 'Last update timestamp'
)
USING iceberg
PARTITIONED BY (months(note_date))
TBLPROPERTIES (
    'format-version' = '2',
    'write.parquet.compression-codec' = 'snappy'
)
COMMENT 'Clinical notes and documentation';

CREATE INDEX IF NOT EXISTS idx_notes_patient ON ehr.clinical_notes(patient_id, note_date);
CREATE INDEX IF NOT EXISTS idx_notes_type ON ehr.clinical_notes(note_type, note_date);

-- Made with Bob
