# Apache Iceberg EMR Tables

This directory contains DDL scripts for creating Apache Iceberg tables in watsonx.data for Electronic Medical Records (EMR) data.

## Table Overview

| Table | File | Description | Partition Strategy |
|-------|------|-------------|-------------------|
| patient_demographics | 01_patient_demographics.sql | Core patient information | By birth year |
| encounters | 02_encounters.sql | Hospital admissions and visits | By admission month |
| diagnoses | 03_04_05_remaining_tables.sql | Patient diagnoses | By diagnosis year |
| medications | 03_04_05_remaining_tables.sql | Medication history | By start year |
| allergies | 03_04_05_remaining_tables.sql | Patient allergies | By onset year |
| lab_results | 03_04_05_remaining_tables.sql | Laboratory test results | By collection month |
| vital_signs_history | 06_vital_signs_history.sql | Historical vital signs | By measurement month |
| procedures | 03_04_05_remaining_tables.sql | Medical procedures | By procedure month |
| immunizations | 03_04_05_remaining_tables.sql | Vaccination records | By administration year |
| clinical_notes | 03_04_05_remaining_tables.sql | Clinical documentation | By note month |

## Deployment Order

Execute the SQL scripts in the following order:

```bash
# 1. Patient Demographics (foundation)
psql -f 01_patient_demographics.sql

# 2. Encounters (hospital visits)
psql -f 02_encounters.sql

# 3. All supporting tables
psql -f 03_04_05_remaining_tables.sql

# 4. Vital Signs History (critical for baseline)
psql -f 06_vital_signs_history.sql
```

## Key Features

### Iceberg Format Version 2
All tables use Iceberg format version 2 for:
- Row-level updates and deletes
- Partition evolution
- Hidden partitioning
- Time travel queries

### Compression
- **Parquet**: Snappy compression for data files
- **Metadata**: Gzip compression for metadata files

### Partitioning Strategy
Tables are partitioned by time-based columns for optimal query performance:
- **Year partitioning**: Demographics, diagnoses, medications, allergies, immunizations
- **Month partitioning**: Encounters, lab results, vitals, procedures, clinical notes

### Indexes
Each table includes indexes on:
- Patient lookup (patient_id, mrn)
- Time-based queries (date columns)
- Status/type filters

## Critical Queries for Alert Context

### Get Patient Context for Alert
```sql
SELECT 
    pd.patient_id,
    pd.mrn,
    pd.first_name,
    pd.last_name,
    pd.age,
    pd.gender,
    e.encounter_id,
    e.admission_date,
    e.primary_diagnosis_description,
    -- Vital signs baseline (last 24 hours)
    AVG(CASE WHEN vs.vital_type = 'heart_rate' THEN vs.value END) as avg_heart_rate,
    AVG(CASE WHEN vs.vital_type = 'oxygen_saturation' THEN vs.value END) as avg_o2_sat,
    AVG(CASE WHEN vs.vital_type = 'blood_pressure_systolic' THEN vs.value END) as avg_bp_systolic,
    -- Active medications
    COLLECT_LIST(m.medication_name) as active_medications,
    -- Known allergies
    COLLECT_LIST(a.allergen) as allergies,
    -- Active diagnoses
    COLLECT_LIST(d.diagnosis_description) as diagnoses
FROM ehr.patient_demographics pd
JOIN ehr.encounters e ON pd.patient_id = e.patient_id
LEFT JOIN ehr.vital_signs_history vs ON pd.patient_id = vs.patient_id 
    AND vs.measurement_date > CURRENT_TIMESTAMP - INTERVAL 24 HOURS
LEFT JOIN ehr.medications m ON pd.patient_id = m.patient_id 
    AND m.status = 'active'
LEFT JOIN ehr.allergies a ON pd.patient_id = a.patient_id 
    AND a.status = 'active'
LEFT JOIN ehr.diagnoses d ON pd.patient_id = d.patient_id 
    AND d.status = 'active'
WHERE pd.patient_id = ?
    AND e.discharge_date IS NULL
GROUP BY pd.patient_id, pd.mrn, pd.first_name, pd.last_name, pd.age, pd.gender,
         e.encounter_id, e.admission_date, e.primary_diagnosis_description;
```

### Get Vital Signs Baseline
```sql
SELECT 
    vital_type,
    AVG(value) as avg_value,
    MIN(value) as min_value,
    MAX(value) as max_value,
    STDDEV(value) as stddev_value,
    COUNT(*) as measurement_count
FROM ehr.vital_signs_history
WHERE patient_id = ?
  AND measurement_date >= CURRENT_TIMESTAMP - INTERVAL 24 HOURS
GROUP BY vital_type;
```

### Check Drug Interactions
```sql
SELECT 
    m1.medication_name as med1,
    m2.medication_name as med2,
    m1.generic_name as generic1,
    m2.generic_name as generic2
FROM ehr.medications m1
CROSS JOIN ehr.medications m2
WHERE m1.patient_id = ?
  AND m2.patient_id = ?
  AND m1.status = 'active'
  AND m2.status = 'active'
  AND m1.medication_id < m2.medication_id;
```

## Data Retention

| Table | Retention Period | Reason |
|-------|------------------|--------|
| patient_demographics | 7 years | HIPAA requirement |
| encounters | 7 years | HIPAA requirement |
| diagnoses | 7 years | HIPAA requirement |
| medications | 7 years | HIPAA requirement |
| allergies | Permanent | Patient safety |
| lab_results | 7 years | HIPAA requirement |
| vital_signs_history | 7 years | HIPAA requirement |
| procedures | 7 years | HIPAA requirement |
| immunizations | Permanent | Public health |
| clinical_notes | 7 years | HIPAA requirement |

## Maintenance Tasks

### Compact Small Files
```sql
CALL system.rewrite_data_files('ehr.vital_signs_history');
```

### Expire Old Snapshots
```sql
CALL system.expire_snapshots('ehr.vital_signs_history', 
    TIMESTAMP '2026-04-21 00:00:00');
```

### Remove Old Data
```sql
DELETE FROM ehr.vital_signs_history
WHERE measurement_date < CURRENT_TIMESTAMP - INTERVAL 7 YEARS;
```

### Table Statistics
```sql
SELECT 
    COUNT(*) as total_records,
    COUNT(DISTINCT patient_id) as unique_patients,
    MIN(measurement_date) as earliest,
    MAX(measurement_date) as latest
FROM ehr.vital_signs_history;
```

## Integration with Kafka

### Real-time to Historical Migration
Vital signs from Kafka topics should be periodically migrated to the historical table:

```sql
-- This would typically run as a Flink SQL job
INSERT INTO ehr.vital_signs_history
SELECT 
    CONCAT('VS-', UUID()) as vital_sign_id,
    patientId as patient_id,
    patientId as mrn,
    encounterId as encounter_id,
    CAST(timestamp AS TIMESTAMP) as measurement_date,
    'heart_rate' as vital_type,
    criticalVitals.heartRate.value as value,
    criticalVitals.heartRate.unit as unit,
    criticalVitals.heartRate.status as status,
    NULL as measured_by,
    CONCAT(location.unit, '-', location.room) as location,
    deviceId as device_id,
    NULL as notes,
    CURRENT_TIMESTAMP as created_date
FROM kafka_critical_vitals_table
WHERE criticalVitals.heartRate.value IS NOT NULL;
```

## Security

### Access Control
```sql
-- Grant read access to watsonx Orchestrate service account
GRANT SELECT ON ehr.* TO 'watsonx_orchestrate_sa';

-- Grant write access to data pipeline service account
GRANT INSERT, UPDATE, DELETE ON ehr.* TO 'data_pipeline_sa';
```

### Audit Logging
All queries against these tables should be logged for HIPAA compliance.

## Performance Tuning

### Optimize for Alert Queries
- Partition by time for efficient time-range queries
- Index on patient_id for fast patient lookups
- Use columnar format (Parquet) for analytical queries
- Compact small files regularly

### Query Best Practices
1. Always filter by partition columns (dates)
2. Use patient_id in WHERE clause
3. Limit result sets with TOP/LIMIT
4. Use appropriate aggregations
5. Leverage indexes

## Troubleshooting

### Slow Queries
- Check partition pruning with EXPLAIN
- Verify indexes are being used
- Consider table statistics refresh
- Check for small file problem

### Data Quality
- Validate foreign key relationships
- Check for NULL values in required fields
- Verify date ranges are reasonable
- Monitor duplicate records

## References

- [Apache Iceberg Documentation](https://iceberg.apache.org/)
- [watsonx.data Documentation](https://www.ibm.com/docs/en/watsonx/watsonxdata)
- [HIPAA Compliance Guidelines](https://www.hhs.gov/hipaa)