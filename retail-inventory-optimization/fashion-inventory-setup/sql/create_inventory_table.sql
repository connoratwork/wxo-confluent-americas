-- Create Flink table for fashion inventory events
-- This table reads from the Kafka topic and sets up watermarks for event-time processing

CREATE TABLE `fashion.inventory.events.v1` (
  `key` VARBINARY(2147483647),
  `eventId` VARCHAR(2147483647) NOT NULL,
  `eventType` VARCHAR(2147483647) NOT NULL,
  `eventTime` BIGINT NOT NULL,
  `storeId` VARCHAR(2147483647) NOT NULL,
  `productId` VARCHAR(2147483647) NOT NULL,
  `sku` VARCHAR(2147483647) NOT NULL,
  `size` VARCHAR(2147483647) NOT NULL,
  `color` VARCHAR(2147483647) NOT NULL,
  `season` VARCHAR(2147483647) NOT NULL,
  `category` VARCHAR(2147483647) NOT NULL,
  `brand` VARCHAR(2147483647),
  `style` VARCHAR(2147483647),
  `quantityBefore` INT NOT NULL,
  `quantityAfter` INT NOT NULL,
  `quantityChange` INT NOT NULL,
  `unitPrice` DOUBLE NOT NULL,
  `transactionId` VARCHAR(2147483647),
  `customerId` VARCHAR(2147483647),
  `event_ts` AS TO_TIMESTAMP_LTZ(`eventTime`, 3),
  WATERMARK FOR `event_ts` AS `event_ts` - INTERVAL '30' SECOND
)
DISTRIBUTED BY HASH(`key`) INTO 12 BUCKETS
WITH (
  'changelog.mode' = 'append',
  'connector' = 'confluent',
  'kafka.cleanup-policy' = 'delete',
  'kafka.retention.time' = '604800000 ms',
  'key.format' = 'raw',
  'scan.bounded.mode' = 'unbounded',
  'scan.startup.mode' = 'earliest-offset',
  'value.format' = 'json-registry'
);
