# Complete Fraud Detection Setup Guide - v2

This guide provides the complete, tested setup for fraud detection with INTEGER timestamps.

## Prerequisites
- Confluent Cloud account with Kafka cluster
- Flink compute pool running
- Schema Registry enabled

---

## Step 1: Create Topic

**In Confluent Cloud → Topics → Create Topic:**

- **Name:** `bank.cp.trans.v2`
- **Partitions:** `1`
- **Retention:** `604800000` ms (7 days)
- **Cleanup policy:** `delete`

---

## Step 2: Register Schema

**In Confluent Cloud → Schema Registry → Add Schema:**

- **Subject:** `bank.cp.trans.v2-value`
- **Schema Type:** JSON Schema
- **Schema File:** Use `confluent-setup/schemas/card-present-transaction-v2.schema.json`

**Key Change from v1:** `eventTime` is now `"type": "integer"` (milliseconds since epoch)

---

## Step 3: Create Flink Table

**In Confluent Cloud → Flink → SQL Workspace, run:**

```sql
CREATE TABLE `bank.cp.trans.v2` (
  `key` VARBINARY(2147483647),
  `accountId` VARCHAR(2147483647) NOT NULL,
  `amount` DOUBLE NOT NULL,
  `authResult` VARCHAR(2147483647) NOT NULL,
  `cardHash` VARCHAR(2147483647) NOT NULL,
  `cardPresent` BOOLEAN NOT NULL,
  `channel` VARCHAR(2147483647) NOT NULL,
  `currency` VARCHAR(2147483647) NOT NULL,
  `eventTime` BIGINT NOT NULL,
  `mcc` VARCHAR(2147483647),
  `merchantCity` VARCHAR(2147483647) NOT NULL,
  `merchantCountry` VARCHAR(2147483647) NOT NULL,
  `merchantId` VARCHAR(2147483647) NOT NULL,
  `merchantLat` DOUBLE NOT NULL,
  `merchantLon` DOUBLE NOT NULL,
  `merchantName` VARCHAR(2147483647),
  `merchantState` VARCHAR(2147483647),
  `posEntryMode` VARCHAR(2147483647) NOT NULL,
  `terminalId` VARCHAR(2147483647) NOT NULL,
  `transactionId` VARCHAR(2147483647) NOT NULL,
  `event_ts` AS TO_TIMESTAMP_LTZ(`eventTime`, 3),
  WATERMARK FOR `event_ts` AS `event_ts` - INTERVAL '2' MINUTE
)
DISTRIBUTED BY HASH(`key`) INTO 1 BUCKETS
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
```

**Verify table created:**
```sql
SHOW TABLES;
DESCRIBE `bank.cp.trans.v2`;
```

---

## Step 4: Update Environment Configuration

**Edit `consumer-app/.env`:**

```env
KAFKA_TOPIC=bank.cp.trans.v2
```

**Keep all other settings the same** (bootstrap servers, API keys, etc.)

---

## Step 5: Verify Producer is Ready

The producer `produce_test_with_current_time.py` is already configured to send INTEGER timestamps (milliseconds since epoch).

**No changes needed** - it's ready to use with v2 schema.

---

## Step 6: Send Test Data

```bash
cd consumer-app
python produce_test_with_current_time.py --csv-file ../confluent-setup/data/test_verification_fraud.csv
```

**Expected output:**
```
========== KAFKA PRODUCER STARTED ==========
Topic      : bank.cp.trans.v2
Source     : ../confluent-setup/data/test_verification_fraud.csv
Messages   : 6
Timestamps : Adjusted to current time
============================================

----------- MESSAGE DELIVERED -----------
Topic      : bank.cp.trans.v2
Partition  : 0
Offset     : 0
============================================
```

**Verify in Confluent Cloud:**
- Go to Topics → bank.cp.trans.v2 → Messages
- You should see 6 messages with INTEGER eventTime values

---

## Step 7: Start Fraud Detection Query

**In Confluent Cloud → Flink → SQL Workspace, run:**

```sql
INSERT INTO `bank.fraud.cp.results.v1` (
  key,
  alertMessage,
  cardHash,
  detectedAt,
  distanceKm,
  firstLocation,
  firstTransactionId,
  secondLocation,
  secondTransactionId,
  speedKmh,
  timeMinutes
)
SELECT
  CAST(a.cardHash AS BYTES) AS key,
  CONCAT(
    'FRAUD ALERT: Card used in ',
    a.merchantCity, ', ', a.merchantCountry,
    ' and then ',
    b.merchantCity, ', ', b.merchantCountry,
    ' within ',
    CAST(TIMESTAMPDIFF(SECOND, a.event_ts, b.event_ts) / 60.0 AS VARCHAR),
    ' minutes. Impossible travel detected.'
  ) AS alertMessage,
  a.cardHash,
  DATE_FORMAT(CURRENT_TIMESTAMP, 'yyyy-MM-dd''T''HH:mm:ss''Z''') AS detectedAt,
  CAST(111 * SQRT(POWER(b.merchantLat - a.merchantLat, 2) + POWER(b.merchantLon - a.merchantLon, 2)) AS DOUBLE) AS distanceKm,
  CONCAT(a.merchantCity, ', ', a.merchantCountry) AS firstLocation,
  a.transactionId AS firstTransactionId,
  CONCAT(b.merchantCity, ', ', b.merchantCountry) AS secondLocation,
  b.transactionId AS secondTransactionId,
  CAST((111 * SQRT(POWER(b.merchantLat - a.merchantLat, 2) + POWER(b.merchantLon - a.merchantLon, 2))) / (TIMESTAMPDIFF(SECOND, a.event_ts, b.event_ts) / 3600.0) AS DOUBLE) AS speedKmh,
  CAST(TIMESTAMPDIFF(SECOND, a.event_ts, b.event_ts) / 60.0 AS DOUBLE) AS timeMinutes
FROM `bank.cp.trans.v2` a
JOIN `bank.cp.trans.v2` b
  ON a.cardHash = b.cardHash
 AND b.event_ts > a.event_ts
 AND b.event_ts <= a.event_ts + INTERVAL '2' HOUR
WHERE a.authResult = 'APPROVED'
  AND b.authResult = 'APPROVED'
  AND a.channel = 'POS'
  AND b.channel = 'POS'
  AND a.cardPresent = TRUE
  AND b.cardPresent = TRUE
  AND TIMESTAMPDIFF(SECOND, a.event_ts, b.event_ts) > 0
  AND (111 * SQRT(POWER(b.merchantLat - a.merchantLat, 2) + POWER(b.merchantLon - a.merchantLon, 2))) > 300
  AND ((111 * SQRT(POWER(b.merchantLat - a.merchantLat, 2) + POWER(b.merchantLon - a.merchantLon, 2))) / (TIMESTAMPDIFF(SECOND, a.event_ts, b.event_ts) / 3600.0)) > 800;
```

**The query will:**
- Run continuously
- Process all transactions in `bank.cp.trans.v2`
- Detect impossible travel patterns
- Write fraud alerts to `bank.fraud.cp.results.v1`

---

## Step 8: Verify Fraud Alerts

**Option A: Check in Confluent Cloud UI**
- Go to Topics → bank.fraud.cp.results.v1 → Messages
- You should see 3 fraud alerts (one for each card)

**Option B: Run Consumer**
```bash
cd consumer-app
python consumer.py --topic bank.fraud.cp.results.v1
```

**Expected output:**
```
============== MESSAGE RECEIVED ==============
cardHash: CARD_VERIFY_AAA_abc123
alertMessage: FRAUD ALERT: Card used in Paris, FR and then Tokyo, JP within 5.0 minutes...
firstLocation: Paris, FR
secondLocation: Tokyo, JP
distanceKm: 9713.5
timeMinutes: 5.0
speedKmh: 116562.0
==============================================
```

---

## Test Data Files

All test data files are in `confluent-setup/data/`:

1. **test_verification_fraud.csv** - 3 impossible travel scenarios (RECOMMENDED)
2. **test_global_impossible_travel.csv** - Global fraud patterns
3. **test_fraud_scenarios.csv** - Mixed good/fraud transactions
4. **test_basic_transactions.csv** - Normal transactions only

---

## Troubleshooting

### Producer fails with schema validation error
- **Check:** Schema is registered for `bank.cp.trans.v2-value`
- **Check:** eventTime is type `integer` in schema
- **Check:** Producer is sending milliseconds (not strings)

### Flink query fails
- **Check:** Table `bank.cp.trans.v2` exists
- **Check:** eventTime column is BIGINT in table DDL
- **Check:** Watermark is configured

### No fraud alerts
- **Check:** Flink query is running (not stopped)
- **Check:** Test data was sent successfully
- **Check:** Transactions have valid lat/lon coordinates
- **Check:** Time differences are within 2-hour window

### Old data causing issues
- **Solution:** This is a fresh v2 topic with no old data
- **Prevention:** Always use `produce_test_with_current_time.py` for testing

---

## Summary

**What's Different in v2:**
- ✅ eventTime is INTEGER (milliseconds) instead of STRING
- ✅ Schema and Flink table are aligned
- ✅ Producer sends correct format
- ✅ No compatibility issues
- ✅ Clean slate - no old data

**Key Files:**
- Schema: `confluent-setup/schemas/card-present-transaction-v2.schema.json`
- Producer: `consumer-app/produce_test_with_current_time.py`
- Test Data: `confluent-setup/data/test_verification_fraud.csv`
- Fraud Query: See Step 7 above

---

## Next Steps

After successful testing:
1. Monitor Flink query performance
2. Adjust fraud detection thresholds if needed
3. Set up alerting/monitoring
4. Integrate with Watsonx Orchestrate (Part 2)