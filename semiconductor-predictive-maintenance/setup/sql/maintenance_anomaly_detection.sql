INSERT INTO `fab.maintenance.anomalies` (
    `key`,
    `alertId`,
    `anomalyType`,
    `severity`,
    `timestamp`,
    `fabId`,
    `toolId`,
    `chamberId`,
    `subsystemId`,
    `equipmentType`,
    `metricName`,
    `currentValue`,
    `baselineValue`,
    `deviationPercent`,
    `driftRate`,
    `anomalyScore`,
    `estimatedTimeToFailureHours`,
    `likelyImpact`,
    `recommendation`
)
SELECT
    CAST(toolId AS BYTES) AS key,
    CONCAT('ALERT-', CAST(UNIX_TIMESTAMP() AS STRING), '-', toolId) AS alertId,
    CASE
        WHEN metricName = 'pump_vibration' THEN 'VIBRATION_SPIKE'
        WHEN metricName = 'chamber_pressure' THEN 'PRESSURE_DRIFT'
        WHEN metricName = 'chamber_temperature' THEN 'TEMPERATURE_EXCURSION'
        WHEN metricName = 'rf_power' THEN 'POWER_INSTABILITY'
        ELSE 'PROCESS_DEGRADATION'
    END AS anomalyType,
    CASE
        WHEN ABS((metricValue - baselineValue) / NULLIF(baselineValue, 0)) > 0.40 THEN 'CRITICAL'
        WHEN ABS((metricValue - baselineValue) / NULLIF(baselineValue, 0)) > 0.25 THEN 'HIGH'
        ELSE 'MEDIUM'
    END AS severity,
    DATE_FORMAT(CURRENT_TIMESTAMP, 'yyyy-MM-dd''T''HH:mm:ss''Z''') AS `timestamp`,
    fabId,
    toolId,
    chamberId,
    subsystemId,
    equipmentType,
    metricName,
    metricValue AS currentValue,
    baselineValue,
    CAST(ABS((metricValue - baselineValue) / NULLIF(baselineValue, 0)) * 100 AS DOUBLE) AS deviationPercent,
    CAST(0.0 AS DOUBLE) AS driftRate,
    CAST(ABS((metricValue - baselineValue) / NULLIF(baselineValue, 0)) * 10 AS DOUBLE) AS anomalyScore,
    CAST(
      CASE
        WHEN ABS((metricValue - baselineValue) / NULLIF(baselineValue, 0)) > 0.40 THEN 4
        WHEN ABS((metricValue - baselineValue) / NULLIF(baselineValue, 0)) > 0.25 THEN 12
        ELSE 24
      END AS INT
    ) AS estimatedTimeToFailureHours,
    'Potential throughput loss or unscheduled downtime' AS likelyImpact,
    'Technician review recommended' AS recommendation
FROM `fab.equipment.sensor.events`
WHERE baselineValue IS NOT NULL
  AND ABS((metricValue - baselineValue) / NULLIF(baselineValue, 0)) > 0.15;

-- Made with Bob
