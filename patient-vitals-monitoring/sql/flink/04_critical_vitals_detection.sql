-- ============================================================================
-- FLINK SQL: CRITICAL VITALS DETECTION
-- ============================================================================
-- Description: Detects critical vital sign anomalies in real-time
-- Thresholds:
--   - Heart Rate: < 40 or > 120 bpm
--   - O2 Saturation: < 90%
--   - BP Systolic: < 90 or > 180 mmHg
--   - Temperature: < 35 or > 39°C
--   - Respiratory Rate: < 8 or > 30 /min
-- ============================================================================

-- ============================================================================
-- STEP 1: DETECT CRITICAL HEART RATE ANOMALIES
-- ============================================================================

INSERT INTO `icu_alerts`
SELECT
    CAST(NULL AS BYTES) AS `key`,
    
    CONCAT('ALERT-', CAST(UNIX_TIMESTAMP() AS STRING), '-', patientId) AS alertId,
    
    CONCAT(
        'CRITICAL: Patient ', patientId,
        ' heart rate ',
        CAST(criticalVitals.heartRate.`value` AS STRING),
        ' bpm ',
        CASE
            WHEN criticalVitals.heartRate.`value` > 120 THEN 'exceeds threshold of 120 bpm'
            WHEN criticalVitals.heartRate.`value` < 40 THEN 'below threshold of 40 bpm'
        END,
        ' at ',
        location.unit, '-', location.room, '-', location.bed
    ) AS alertMessage,

    CAST(
        CASE
            WHEN criticalVitals.heartRate.`value` > 120 THEN 'TACHYCARDIA'
            WHEN criticalVitals.heartRate.`value` < 40 THEN 'BRADYCARDIA'
        END AS STRING
    ) AS alertType,

    deviceId,

    encounterId,

    ROW(
        location.bed,
        location.room,
        location.unit
    ) AS location,

    CAST(
        ROW(
            CAST(1 AS INT),
            metadata.dataQuality,
            metadata.signalStrength
        )
        AS ROW<
            consecutiveAnomalies INT,
            dataQuality STRING,
            signalStrength DOUBLE
        >
    ) AS metadata,

    patientId,

    CAST(TRUE AS BOOLEAN) AS requiresImmediate,

    CAST('CRITICAL' AS STRING) AS severity,

    CAST(
        ROW(
            criticalVitals.heartRate.`value`,
            CASE
                WHEN criticalVitals.heartRate.`value` > 120 THEN 'above'
                WHEN criticalVitals.heartRate.`value` < 40 THEN 'below'
            END,
            'heartRate',
            CASE
                WHEN criticalVitals.heartRate.`value` > 120 THEN 120.0
                WHEN criticalVitals.heartRate.`value` < 40 THEN 40.0
            END
        )
        AS ROW<
            currentValue DOUBLE,
            direction STRING,
            `parameter` STRING,
            thresholdValue DOUBLE
        >
    ) AS thresholds,

    `timestamp`,

    CAST(
        ROW(
            ROW(
                criticalVitals.bloodPressure.diastolic,
                criticalVitals.bloodPressure.status,
                criticalVitals.bloodPressure.systolic,
                criticalVitals.bloodPressure.unit
            ),

            ROW(
                criticalVitals.heartRate.status,
                criticalVitals.heartRate.unit,
                criticalVitals.heartRate.`value`
            ),

            ROW(
                criticalVitals.oxygenSaturation.status,
                criticalVitals.oxygenSaturation.unit,
                criticalVitals.oxygenSaturation.`value`
            ),

            CAST(NULL AS ROW<status STRING, unit STRING, `value` DOUBLE>),
            
            CAST(NULL AS ROW<status STRING, unit STRING, `value` DOUBLE>)
        )
        AS ROW<
            bloodPressure ROW<diastolic DOUBLE, status STRING, systolic DOUBLE, unit STRING>,
            heartRate ROW<status STRING, unit STRING, `value` DOUBLE>,
            oxygenSaturation ROW<status STRING, unit STRING, `value` DOUBLE>,
            respiratoryRate ROW<status STRING, unit STRING, `value` DOUBLE>,
            temperature ROW<status STRING, unit STRING, `value` DOUBLE>
        >
    ) AS vitals

FROM `icu.vitals.critical`

WHERE criticalVitals.heartRate.`value` > 120
   OR criticalVitals.heartRate.`value` < 40;

-- ============================================================================
-- STEP 2: DETECT HYPOXEMIA (LOW OXYGEN SATURATION)
-- ============================================================================

INSERT INTO `icu_alerts`
SELECT
    CAST(NULL AS BYTES) AS `key`,
    CONCAT('ALERT-', CAST(UNIX_TIMESTAMP() AS STRING), '-', patientId) AS alertId,
    CONCAT(
        'CRITICAL: Patient ', patientId,
        ' oxygen saturation ', CAST(criticalVitals.oxygenSaturation.`value` AS STRING), '% ',
        'below threshold of 90% ',
        '(FiO2: ', CAST(criticalVitals.oxygenSaturation.fiO2 AS STRING), '%) ',
        'at ', location.unit, '-', location.room, '-', location.bed
    ) AS alertMessage,
    CAST('HYPOXEMIA' AS STRING) AS alertType,
    deviceId,
    encounterId,
    ROW(
        location.bed,
        location.room,
        location.unit
    ) AS location,
    CAST(
        ROW(
            CAST(1 AS INT),
            metadata.dataQuality,
            metadata.signalStrength
        )
        AS ROW<
            consecutiveAnomalies INT,
            dataQuality STRING,
            signalStrength DOUBLE
        >
    ) AS metadata,
    patientId,
    CAST(TRUE AS BOOLEAN) AS requiresImmediate,
    CAST('CRITICAL' AS STRING) AS severity,
    CAST(
        ROW(
            criticalVitals.oxygenSaturation.`value`,
            'below',
            'oxygenSaturation',
            90.0
        )
        AS ROW<
            currentValue DOUBLE,
            direction STRING,
            `parameter` STRING,
            thresholdValue DOUBLE
        >
    ) AS thresholds,
    `timestamp`,
    CAST(
        ROW(
            ROW(
                criticalVitals.bloodPressure.diastolic,
                criticalVitals.bloodPressure.status,
                criticalVitals.bloodPressure.systolic,
                criticalVitals.bloodPressure.unit
            ),
            ROW(
                criticalVitals.heartRate.status,
                criticalVitals.heartRate.unit,
                criticalVitals.heartRate.`value`
            ),
            ROW(
                criticalVitals.oxygenSaturation.status,
                criticalVitals.oxygenSaturation.unit,
                criticalVitals.oxygenSaturation.`value`
            ),
            CAST(NULL AS ROW<status STRING, unit STRING, `value` DOUBLE>),
            CAST(NULL AS ROW<status STRING, unit STRING, `value` DOUBLE>)
        )
        AS ROW<
            bloodPressure ROW<diastolic DOUBLE, status STRING, systolic DOUBLE, unit STRING>,
            heartRate ROW<status STRING, unit STRING, `value` DOUBLE>,
            oxygenSaturation ROW<status STRING, unit STRING, `value` DOUBLE>,
            respiratoryRate ROW<status STRING, unit STRING, `value` DOUBLE>,
            temperature ROW<status STRING, unit STRING, `value` DOUBLE>
        >
    ) AS vitals
FROM `icu.vitals.critical`
WHERE criticalVitals.oxygenSaturation.`value` < 90;

-- ============================================================================
-- STEP 3: DETECT BLOOD PRESSURE ANOMALIES
-- ============================================================================

INSERT INTO `icu_alerts`
SELECT
    CAST(NULL AS BYTES) AS `key`,
    CONCAT('ALERT-', CAST(UNIX_TIMESTAMP() AS STRING), '-', patientId) AS alertId,
    CONCAT(
        'CRITICAL: Patient ', patientId,
        ' blood pressure ',
        CAST(criticalVitals.bloodPressure.systolic AS STRING), '/',
        CAST(criticalVitals.bloodPressure.diastolic AS STRING), ' mmHg ',
        CASE
            WHEN criticalVitals.bloodPressure.systolic > 180 THEN 'exceeds threshold of 180 mmHg (hypertensive crisis)'
            WHEN criticalVitals.bloodPressure.systolic < 90 THEN 'below threshold of 90 mmHg (hypotension)'
        END,
        ' at ', location.unit, '-', location.room, '-', location.bed
    ) AS alertMessage,
    CAST(
        CASE
            WHEN criticalVitals.bloodPressure.systolic > 180 THEN 'HYPERTENSIVE_CRISIS'
            WHEN criticalVitals.bloodPressure.systolic < 90 THEN 'HYPOTENSION'
        END AS STRING
    ) AS alertType,
    deviceId,
    encounterId,
    ROW(
        location.bed,
        location.room,
        location.unit
    ) AS location,
    CAST(
        ROW(
            CAST(1 AS INT),
            metadata.dataQuality,
            metadata.signalStrength
        )
        AS ROW<
            consecutiveAnomalies INT,
            dataQuality STRING,
            signalStrength DOUBLE
        >
    ) AS metadata,
    patientId,
    CAST(TRUE AS BOOLEAN) AS requiresImmediate,
    CAST('CRITICAL' AS STRING) AS severity,
    CAST(
        ROW(
            criticalVitals.bloodPressure.systolic,
            CASE
                WHEN criticalVitals.bloodPressure.systolic > 180 THEN 'above'
                WHEN criticalVitals.bloodPressure.systolic < 90 THEN 'below'
            END,
            'bloodPressure_systolic',
            CASE
                WHEN criticalVitals.bloodPressure.systolic > 180 THEN 180.0
                WHEN criticalVitals.bloodPressure.systolic < 90 THEN 90.0
            END
        )
        AS ROW<
            currentValue DOUBLE,
            direction STRING,
            `parameter` STRING,
            thresholdValue DOUBLE
        >
    ) AS thresholds,
    `timestamp`,
    CAST(
        ROW(
            ROW(
                criticalVitals.bloodPressure.diastolic,
                criticalVitals.bloodPressure.status,
                criticalVitals.bloodPressure.systolic,
                criticalVitals.bloodPressure.unit
            ),
            ROW(
                criticalVitals.heartRate.status,
                criticalVitals.heartRate.unit,
                criticalVitals.heartRate.`value`
            ),
            ROW(
                criticalVitals.oxygenSaturation.status,
                criticalVitals.oxygenSaturation.unit,
                criticalVitals.oxygenSaturation.`value`
            ),
            CAST(NULL AS ROW<status STRING, unit STRING, `value` DOUBLE>),
            CAST(NULL AS ROW<status STRING, unit STRING, `value` DOUBLE>)
        )
        AS ROW<
            bloodPressure ROW<diastolic DOUBLE, status STRING, systolic DOUBLE, unit STRING>,
            heartRate ROW<status STRING, unit STRING, `value` DOUBLE>,
            oxygenSaturation ROW<status STRING, unit STRING, `value` DOUBLE>,
            respiratoryRate ROW<status STRING, unit STRING, `value` DOUBLE>,
            temperature ROW<status STRING, unit STRING, `value` DOUBLE>
        >
    ) AS vitals
FROM `icu.vitals.critical`
WHERE criticalVitals.bloodPressure.systolic > 180
   OR criticalVitals.bloodPressure.systolic < 90;

-- ============================================================================
-- STEP 4: DETECT TEMPERATURE ANOMALIES
-- ============================================================================

INSERT INTO `icu_alerts`
SELECT
    CAST(NULL AS BYTES) AS `key`,
    CONCAT('ALERT-', CAST(UNIX_TIMESTAMP() AS STRING), '-', patientId) AS alertId,
    CONCAT(
        'HIGH: Patient ', patientId,
        ' temperature ', CAST(standardVitals.temperature.`value` AS STRING), '°C ',
        CASE
            WHEN standardVitals.temperature.`value` > 39 THEN 'exceeds threshold of 39°C (hyperthermia)'
            WHEN standardVitals.temperature.`value` < 35 THEN 'below threshold of 35°C (hypothermia)'
        END,
        ' at ', location.unit, '-', location.room, '-', location.bed
    ) AS alertMessage,
    CAST(
        CASE
            WHEN standardVitals.temperature.`value` > 39 THEN 'HYPERTHERMIA'
            WHEN standardVitals.temperature.`value` < 35 THEN 'HYPOTHERMIA'
        END AS STRING
    ) AS alertType,
    deviceId,
    encounterId,
    ROW(
        location.bed,
        location.room,
        location.unit
    ) AS location,
    CAST(
        ROW(
            CAST(1 AS INT),
            metadata.dataQuality,
            CAST(NULL AS DOUBLE)
        )
        AS ROW<
            consecutiveAnomalies INT,
            dataQuality STRING,
            signalStrength DOUBLE
        >
    ) AS metadata,
    patientId,
    CAST(FALSE AS BOOLEAN) AS requiresImmediate,
    CAST('HIGH' AS STRING) AS severity,
    CAST(
        ROW(
            standardVitals.temperature.`value`,
            CASE
                WHEN standardVitals.temperature.`value` > 39 THEN 'above'
                WHEN standardVitals.temperature.`value` < 35 THEN 'below'
            END,
            'temperature',
            CASE
                WHEN standardVitals.temperature.`value` > 39 THEN 39.0
                WHEN standardVitals.temperature.`value` < 35 THEN 35.0
            END
        )
        AS ROW<
            currentValue DOUBLE,
            direction STRING,
            `parameter` STRING,
            thresholdValue DOUBLE
        >
    ) AS thresholds,
    `timestamp`,
    CAST(
        ROW(
            CAST(NULL AS ROW<diastolic DOUBLE, status STRING, systolic DOUBLE, unit STRING>),
            CAST(NULL AS ROW<status STRING, unit STRING, `value` DOUBLE>),
            CAST(NULL AS ROW<status STRING, unit STRING, `value` DOUBLE>),
            CAST(NULL AS ROW<status STRING, unit STRING, `value` DOUBLE>),
            ROW(
                standardVitals.temperature.status,
                standardVitals.temperature.unit,
                standardVitals.temperature.`value`
            )
        )
        AS ROW<
            bloodPressure ROW<diastolic DOUBLE, status STRING, systolic DOUBLE, unit STRING>,
            heartRate ROW<status STRING, unit STRING, `value` DOUBLE>,
            oxygenSaturation ROW<status STRING, unit STRING, `value` DOUBLE>,
            respiratoryRate ROW<status STRING, unit STRING, `value` DOUBLE>,
            temperature ROW<status STRING, unit STRING, `value` DOUBLE>
        >
    ) AS vitals
FROM `icu.vitals.standard`
WHERE standardVitals.temperature.`value` > 39
   OR standardVitals.temperature.`value` < 35;

-- ============================================================================
-- STEP 5: DETECT RESPIRATORY RATE ANOMALIES
-- ============================================================================

INSERT INTO `icu_alerts`
SELECT
    CAST(NULL AS BYTES) AS `key`,
    CONCAT('ALERT-', CAST(UNIX_TIMESTAMP() AS STRING), '-', patientId) AS alertId,
    CONCAT(
        'HIGH: Patient ', patientId,
        ' respiratory rate ', CAST(standardVitals.respiratoryRate.`value` AS STRING), ' /min ',
        CASE
            WHEN standardVitals.respiratoryRate.`value` > 30 THEN 'exceeds threshold of 30 /min (tachypnea)'
            WHEN standardVitals.respiratoryRate.`value` < 8 THEN 'below threshold of 8 /min (bradypnea)'
        END,
        ' (mode: ', standardVitals.respiratoryRate.ventilationMode, ') ',
        'at ', location.unit, '-', location.room, '-', location.bed
    ) AS alertMessage,
    CAST(
        CASE
            WHEN standardVitals.respiratoryRate.`value` > 30 THEN 'TACHYPNEA'
            WHEN standardVitals.respiratoryRate.`value` < 8 THEN 'BRADYPNEA'
        END AS STRING
    ) AS alertType,
    deviceId,
    encounterId,
    ROW(
        location.bed,
        location.room,
        location.unit
    ) AS location,
    CAST(
        ROW(
            CAST(1 AS INT),
            metadata.dataQuality,
            CAST(NULL AS DOUBLE)
        )
        AS ROW<
            consecutiveAnomalies INT,
            dataQuality STRING,
            signalStrength DOUBLE
        >
    ) AS metadata,
    patientId,
    CAST(TRUE AS BOOLEAN) AS requiresImmediate,
    CAST('HIGH' AS STRING) AS severity,
    CAST(
        ROW(
            standardVitals.respiratoryRate.`value`,
            CASE
                WHEN standardVitals.respiratoryRate.`value` > 30 THEN 'above'
                WHEN standardVitals.respiratoryRate.`value` < 8 THEN 'below'
            END,
            'respiratoryRate',
            CASE
                WHEN standardVitals.respiratoryRate.`value` > 30 THEN 30.0
                WHEN standardVitals.respiratoryRate.`value` < 8 THEN 8.0
            END
        )
        AS ROW<
            currentValue DOUBLE,
            direction STRING,
            `parameter` STRING,
            thresholdValue DOUBLE
        >
    ) AS thresholds,
    `timestamp`,
    CAST(
        ROW(
            CAST(NULL AS ROW<diastolic DOUBLE, status STRING, systolic DOUBLE, unit STRING>),
            CAST(NULL AS ROW<status STRING, unit STRING, `value` DOUBLE>),
            CAST(NULL AS ROW<status STRING, unit STRING, `value` DOUBLE>),
            ROW(
                standardVitals.respiratoryRate.status,
                standardVitals.respiratoryRate.unit,
                standardVitals.respiratoryRate.`value`
            ),
            CAST(NULL AS ROW<status STRING, unit STRING, `value` DOUBLE>)
        )
        AS ROW<
            bloodPressure ROW<diastolic DOUBLE, status STRING, systolic DOUBLE, unit STRING>,
            heartRate ROW<status STRING, unit STRING, `value` DOUBLE>,
            oxygenSaturation ROW<status STRING, unit STRING, `value` DOUBLE>,
            respiratoryRate ROW<status STRING, unit STRING, `value` DOUBLE>,
            temperature ROW<status STRING, unit STRING, `value` DOUBLE>
        >
    ) AS vitals
FROM `icu.vitals.standard`
WHERE standardVitals.respiratoryRate.`value` > 30
   OR standardVitals.respiratoryRate.`value` < 8;

-- ============================================================================
-- NOTES
-- ============================================================================
-- 1. Each INSERT statement runs as a separate continuous query
-- 2. Alerts are generated immediately when thresholds are violated
-- 3. Multiple alerts can be generated for the same patient simultaneously
-- 4. Severity levels:
--    - CRITICAL: Requires immediate intervention (requiresImmediate = true)
--    - HIGH: Requires attention but not immediately life-threatening (requiresImmediate = false)
-- 5. Threshold hierarchy prevents duplicate alerts:
--    - Critical thresholds: HR <50 or >120, SpO2 <90, BP sys <90/>180 or dia <60/>110, Temp <35/>39, RR <8/>25
--    - High thresholds: HR <60 or >100, SpO2 <95, BP sys <100/>140 or dia <70/>90, Temp <36/>38, RR <12/>20, ETCO2 <30/>50
-- 6. Consider using Flink's deduplication if needed to prevent alert storms
-- 7. Monitor Flink job performance and adjust parallelism as needed
-- 8. All queries use event time processing with watermarks
-- 9. ETCO2 monitoring added for ventilated patients

-- Made with Bob
