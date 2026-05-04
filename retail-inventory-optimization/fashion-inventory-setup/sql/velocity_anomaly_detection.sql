-- Velocity Anomaly Detection Query
-- Detects when sales velocity exceeds threshold
-- Generates alerts for items at risk of stockout

-- First, create the results table if it doesn't exist
CREATE TABLE IF NOT EXISTS `fashion.velocity.anomalies.v1` (
  `key` VARBINARY(2147483647),
  `alertId` VARCHAR(2147483647) NOT NULL,
  `anomalyType` VARCHAR(2147483647) NOT NULL,
  `severity` VARCHAR(2147483647) NOT NULL,
  `timestamp` VARCHAR(2147483647) NOT NULL,
  `storeId` VARCHAR(2147483647) NOT NULL,
  `productId` VARCHAR(2147483647) NOT NULL,
  `sku` VARCHAR(2147483647) NOT NULL,
  `size` VARCHAR(2147483647) NOT NULL,
  `color` VARCHAR(2147483647) NOT NULL,
  `season` VARCHAR(2147483647) NOT NULL,
  `category` VARCHAR(2147483647) NOT NULL,
  `brand` VARCHAR(2147483647),
  `currentVelocity` DOUBLE NOT NULL,
  `baselineVelocity` DOUBLE NOT NULL,
  `velocityRatio` DOUBLE NOT NULL,
  `currentStock` INT NOT NULL,
  `hoursToStockout` INT NOT NULL,
  `estimatedValue` DOUBLE NOT NULL,
  `recommendation` VARCHAR(2147483647) NOT NULL
)
DISTRIBUTED BY HASH(`key`) INTO 12 BUCKETS
WITH (
  'changelog.mode' = 'append',
  'connector' = 'confluent',
  'kafka.cleanup-policy' = 'delete',
  'kafka.retention.time' = '604800000 ms',
  'key.format' = 'raw',
  'value.format' = 'json-registry'
);

-- Detect velocity anomalies and generate alerts
-- Simplified version for append-only mode
INSERT INTO `fashion.velocity.anomalies.v1` (
    `key`,
    `alertId`,
    `anomalyType`,
    `severity`,
    `timestamp`,
    `storeId`,
    `productId`,
    `sku`,
    `size`,
    `color`,
    `season`,
    `category`,
    `brand`,
    `currentVelocity`,
    `baselineVelocity`,
    `velocityRatio`,
    `currentStock`,
    `hoursToStockout`,
    `estimatedValue`,
    `recommendation`
)
SELECT
    CAST(sku AS BYTES) AS key,
    CONCAT('ALERT-', CAST(UNIX_TIMESTAMP() AS STRING), '-', sku) as alertId,
    'VELOCITY_SPIKE' as anomalyType,
    CASE
        WHEN ABS(quantityChange) > 20 THEN 'CRITICAL'
        WHEN ABS(quantityChange) > 10 THEN 'HIGH'
        ELSE 'MEDIUM'
    END as severity,
    DATE_FORMAT(CURRENT_TIMESTAMP, 'yyyy-MM-dd''T''HH:mm:ss''Z''') AS `timestamp`,
    storeId,
    productId,
    sku,
    size,
    color,
    season,
    category,
    brand,
    CAST(ABS(quantityChange) AS DOUBLE) as currentVelocity,
    CAST(2.0 AS DOUBLE) as baselineVelocity,  -- Assumed baseline
    CAST(ABS(quantityChange) / 2.0 AS DOUBLE) as velocityRatio,
    quantityAfter as currentStock,
    CAST(quantityAfter / NULLIF(ABS(quantityChange), 0) AS INT) as hoursToStockout,
    CAST(quantityAfter * unitPrice AS DOUBLE) as estimatedValue,
    'IMMEDIATE_ACTION_REQUIRED' as recommendation
FROM `fashion.inventory.events.v1`
WHERE eventType = 'SALE'
    AND ABS(quantityChange) >= 5;  -- Significant quantity change (removed stockout filter for testing)
