-- ============================================================================
-- FLINK SQL: CREATE CRITICAL VITALS TABLE
-- ============================================================================
-- Description: Creates Flink table for icu.vitals.critical Kafka topic
-- Purpose: Real-time processing of high-frequency critical vital signs
-- Frequency: 1-5 second intervals
-- ============================================================================

CREATE TABLE `icu.vitals.critical` (
    -- Patient Identification
    patientId STRING COMMENT 'Unique patient identifier (MRN)',
    encounterId STRING COMMENT 'Unique encounter/admission identifier',
    deviceId STRING COMMENT 'Monitoring device identifier',
    
    -- Timestamp
    `timestamp` STRING COMMENT 'ISO 8601 timestamp of measurement',
    
    -- Location
    location ROW<
        `unit` STRING,
        room STRING,
        bed STRING
    > COMMENT 'Patient location in ICU',
    
    -- Critical Vitals
    criticalVitals ROW<
        heartRate ROW<
            `value` DOUBLE,
            `unit` STRING,
            `status` STRING,
            `source` STRING
        >,
        oxygenSaturation ROW<
            `value` DOUBLE,
            `unit` STRING,
            `status` STRING,
            fiO2 DOUBLE
        >,
        bloodPressure ROW<
            systolic DOUBLE,
            diastolic DOUBLE,
            `mean` DOUBLE,
            `unit` STRING,
            `status` STRING,
            `method` STRING
        >
    > COMMENT 'Critical vital signs measurements',
    
    -- Metadata
    metadata ROW<
        dataQuality STRING,
        signalStrength DOUBLE
    > COMMENT 'Data quality metadata',
    
    -- Event Time (computed from timestamp string)
    event_time AS TO_TIMESTAMP(`timestamp`),
    
    -- Watermark for event time processing
    WATERMARK FOR event_time AS event_time - INTERVAL '10' SECOND
    
) WITH (
    'value.format' = 'json-registry'
);

-- ============================================================================
-- VERIFY TABLE CREATION
-- ============================================================================

-- View table schema
DESCRIBE `icu_vitals_critical`;

-- Sample query to verify data flow
-- SELECT
--     patientId,
--     event_time,
--     criticalVitals.heartRate.`value` as heartRate,
--     criticalVitals.oxygenSaturation.`value` as o2Sat,
--     criticalVitals.bloodPressure.systolic as bpSystolic,
--     location.`unit`,
--     location.room,
--     location.bed
-- FROM `icu_vitals_critical`
-- LIMIT 10;

-- ============================================================================
-- NOTES
-- ============================================================================
-- 1. Replace ${BOOTSTRAP_SERVERS} with your Confluent Cloud bootstrap servers
-- 2. Watermark allows 10 seconds for late-arriving events
-- 3. Event time is derived from the timestamp field
-- 4. JSON format with error tolerance for robustness
-- 5. Starts reading from latest offset (change to 'earliest-offset' for historical data)

-- Made with Bob
