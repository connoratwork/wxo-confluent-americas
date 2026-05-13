-- ============================================================================
-- FLINK SQL: CREATE STANDARD VITALS TABLE
-- ============================================================================
-- Description: Creates Flink table for icu.vitals.standard Kafka topic
-- Purpose: Real-time processing of standard frequency vital signs
-- Frequency: 15-60 second intervals
-- ============================================================================

CREATE TABLE `icu_vitals_standard` (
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
    
    -- Standard Vitals
    standardVitals ROW<
        temperature ROW<
            `value` DOUBLE,
            `unit` STRING,
            `status` STRING,
            site STRING
        >,
        respiratoryRate ROW<
            `value` DOUBLE,
            `unit` STRING,
            `status` STRING,
            ventilationMode STRING
        >,
        endTidalCO2 ROW<
            `value` DOUBLE,
            `unit` STRING,
            `status` STRING
        >
    > COMMENT 'Standard vital signs measurements',
    
    -- Metadata
    metadata ROW<
        dataQuality STRING,
        batteryLevel DOUBLE
    > COMMENT 'Device metadata',
    
    -- Event Time (computed from timestamp string)
    event_time AS TO_TIMESTAMP(`timestamp`),
    
    -- Watermark for event time processing
    WATERMARK FOR event_time AS event_time - INTERVAL '30' SECOND
    
) WITH (
    'value.format' = 'json-registry'
);

-- ============================================================================
-- VERIFY TABLE CREATION
-- ============================================================================

-- View table schema
DESCRIBE `icu_vitals_standard`;

-- Sample query to verify data flow
-- SELECT
--     patientId,
--     event_time,
--     standardVitals.temperature.`value` as temperature,
--     standardVitals.respiratoryRate.`value` as respRate,
--     standardVitals.endTidalCO2.`value` as etCO2,
--     location.`unit`,
--     location.room,
--     location.bed
-- FROM `icu_vitals_standard`
-- LIMIT 10;

-- ============================================================================
-- NOTES
-- ============================================================================
-- 1. Watermark allows 30 seconds for late-arriving events (longer than critical)
-- 2. Uses json-registry format for Schema Registry integration
-- 3. Event time is derived from the timestamp field
-- 4. Table name matches Kafka topic pattern for automatic mapping

-- Made with Bob
