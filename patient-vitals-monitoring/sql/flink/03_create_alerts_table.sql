-- ============================================================================
-- FLINK SQL: CREATE ALERTS TABLE (SINK)
-- ============================================================================
-- Description: Creates Flink table for icu.vitals.alerts Kafka topic (output)
-- Purpose: Write critical vitals alerts detected by Flink SQL queries
-- ============================================================================

CREATE TABLE vitals_alerts_table (
    -- Alert Identification
    alertId STRING COMMENT 'Unique alert identifier',
    patientId STRING COMMENT 'Patient MRN',
    encounterId STRING COMMENT 'Encounter identifier',
    `timestamp` STRING COMMENT 'Alert generation timestamp',
    
    -- Alert Details
    alertType STRING COMMENT 'Type of critical condition',
    severity STRING COMMENT 'Alert severity: CRITICAL, HIGH, MEDIUM',
    
    -- Location
    location ROW<
        unit STRING,
        room STRING,
        bed STRING
    > COMMENT 'Patient location',
    
    -- Current Vitals
    vitals ROW<
        heartRate ROW<
            value DOUBLE,
            unit STRING,
            status STRING
        >,
        oxygenSaturation ROW<
            value DOUBLE,
            unit STRING,
            status STRING
        >,
        bloodPressure ROW<
            systolic DOUBLE,
            diastolic DOUBLE,
            unit STRING,
            status STRING
        >,
        temperature ROW<
            value DOUBLE,
            unit STRING,
            status STRING
        >,
        respiratoryRate ROW<
            value DOUBLE,
            unit STRING,
            status STRING
        >
    > COMMENT 'Current vital signs',
    
    -- Threshold Information
    thresholds ROW<
        parameter STRING,
        currentValue DOUBLE,
        thresholdValue DOUBLE,
        direction STRING
    > COMMENT 'Violated thresholds',
    
    -- Device and Message
    deviceId STRING COMMENT 'Monitoring device',
    alertMessage STRING COMMENT 'Human-readable alert message',
    requiresImmediate BOOLEAN COMMENT 'Requires immediate attention',
    
    -- Metadata
    metadata ROW<
        dataQuality STRING,
        signalStrength DOUBLE,
        consecutiveAnomalies INT
    > COMMENT 'Alert metadata'
    
) WITH (
    'connector' = 'kafka',
    'topic' = 'icu.vitals.alerts',
    'properties.bootstrap.servers' = '${pkc-921jm.us-east-2.aws.confluent.cloud:9092}',
    'format' = 'json',
    'json.fail-on-missing-field' = 'false',
    'json.ignore-parse-errors' = 'false'
);

-- ============================================================================
-- VERIFY TABLE CREATION
-- ============================================================================

-- View table schema
DESCRIBE vitals_alerts_table;

-- ============================================================================
-- NOTES
-- ============================================================================
-- 1. This is a SINK table - data flows FROM Flink TO Kafka
-- 2. Replace ${BOOTSTRAP_SERVERS} with your Confluent Cloud bootstrap servers
-- 3. Alerts are written in JSON format
-- 4. No watermark needed for sink tables
-- 5. Used by detection queries to output alerts

-- Made with Bob
