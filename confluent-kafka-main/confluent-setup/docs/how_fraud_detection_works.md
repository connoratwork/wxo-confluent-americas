# How Fraud Detection Works (V2)

## Overview

The fraud detection system automatically detects impossible travel patterns from card-present transactions and writes fraud alerts to a results topic using Flink SQL's `INSERT INTO` statement.

**Current Version:** V2 (INTEGER timestamps, business-readable output)

## The Magic: INSERT INTO

```sql
INSERT INTO `bank.fraud.cp.results.v1`
SELECT
  -- fraud detection query here
FROM `bank.cp.trans.v2` a
JOIN `bank.cp.trans.v2` b
  -- self-join on cardHash
WHERE
  -- impossible travel filters
```

## How It Works

### Step-by-Step Flow:

```
┌─────────────────────────────────────────────────────────────┐
│  1. New Transaction Arrives                                 │
│     Topic: bank.cp.trans.v2                                 │
│     ┌──────────────────────────────────────────┐           │
│     │ Card: CARD_DAVID_004                     │           │
│     │ Location: Miami, US                      │           │
│     │ Coords: (25.7617, -80.1918)             │           │
│     │ Amount: $75.00                           │           │
│     │ eventTime: 1745625600000 (INTEGER)      │           │
│     └──────────────────────────────────────────┘           │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│  2. Flink SQL Continuously Monitors                         │
│     Running Query: fraud_detection_v2.sql                   │
│     ┌──────────────────────────────────────────┐           │
│     │ Self-join on cardHash                    │           │
│     │ Check: Within 2 hours?                   │           │
│     │ Calculate: Distance & Speed              │           │
│     │ Filter: > 300km AND > 800km/h?          │           │
│     └──────────────────────────────────────────┘           │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│  3. Fraud Detected!                                         │
│     ┌──────────────────────────────────────────┐           │
│     │ Miami, US → Tokyo, JP                    │           │
│     │ Distance: 24,427 km                      │           │
│     │ Time: 10 minutes                         │           │
│     │ Speed: 146,563 km/h (IMPOSSIBLE!)       │           │
│     └──────────────────────────────────────────┘           │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│  4. INSERT INTO Writes to Results Topic                    │
│     Topic: bank.fraud.cp.results.v1                        │
│     ┌──────────────────────────────────────────┐           │
│     │ {                                        │           │
│     │   "cardHash": "CARD_DAVID_004",         │           │
│     │   "first_city": "Miami",                │           │
│     │   "first_country": "US",                │           │
│     │   "second_city": "Tokyo",               │           │
│     │   "second_country": "JP",               │           │
│     │   "distance_km": 24427,                 │           │
│     │   "elapsed_minutes": 10,                │           │
│     │   "speed_kmh": 146563                   │           │
│     │ }                                        │           │
│     └──────────────────────────────────────────┘           │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│  5. Ready for Consumption                                   │
│     consume_fraud_alerts.py or Watsonx Orchestrate         │
│     ┌──────────────────────────────────────────┐           │
│     │ 🚨 FRAUD DETECTED                        │           │
│     │ Card: CARD_DAVID_004                     │           │
│     │ Miami, US → Tokyo, JP                    │           │
│     │ Distance: 24427 km in 10 min             │           │
│     │ Speed: 146563 km/h                       │           │
│     └──────────────────────────────────────────┘           │
└─────────────────────────────────────────────────────────────┘
```

## Key Components

### 1. INSERT INTO Statement
```sql
INSERT INTO `bank.fraud.cp.results.v1`
```
- **Purpose:** Tells Flink to write query results to a Kafka topic
- **Automatic:** Happens for every row that matches the fraud criteria
- **Continuous:** Runs 24/7, processing all new transactions
- **Real-time:** Fraud alerts appear within seconds

### 2. The Topics
- **Input Topic:** `bank.cp.trans.v2` (card-present transactions with INTEGER timestamps)
- **Output Topic:** `bank.fraud.cp.results.v1` (fraud alerts)
- **Purpose:** Stores all detected fraud events
- **Consumers:** `consume_fraud_alerts.py`, Watsonx Orchestrate agents, monitoring dashboards

### 3. Flink SQL Job
- **Runs continuously** in Confluent Cloud
- **Processes** every new transaction automatically
- **Writes** fraud alerts immediately when detected
- **Survives** restarts with checkpointing

## What Gets Written to Results Topic?

Every fraud alert includes:

```json
{
  "cardHash": "CARD_DAVID_004",
  "first_txn_id": "TXN-MIAMI-001",
  "first_event_ts": 1745625600000,
  "first_city": "Miami",
  "first_country": "US",
  "first_lat": 25.7617,
  "first_lon": -80.1918,
  "second_txn_id": "TXN-TOKYO-001",
  "second_event_ts": 1745626200000,
  "second_city": "Tokyo",
  "second_country": "JP",
  "second_lat": 35.6762,
  "second_lon": 139.6503,
  "elapsed_minutes": 10,
  "distance_km": 24427.0,
  "speed_kmh": 146563.0
}
```

**Note:** `eventTime` fields are INTEGER (milliseconds since epoch), not ISO 8601 strings.

## How to Verify It's Working

### 1. Check Flink Job Status
```
Confluent Cloud → Flink → Running statements
- Status should be "Running"
- Check metrics for throughput
```

### 2. View Results Topic
```
Confluent Cloud → Topics → bank.fraud.cp.results.v1 → Messages
- You should see fraud alerts appearing
- Each message is a detected fraud event
```

### 3. Consume Results with Python
```bash
cd consumer-app

# Ensure .env has correct topic
KAFKA_TOPIC=bank.fraud.cp.results.v1

# Run dedicated fraud alert consumer
python consume_fraud_alerts.py
```

You'll see business-readable fraud alerts:
```
🚨 FRAUD DETECTED | Card: CARD_DAVID_004 | Miami, US → Tokyo, JP | Distance: 24427 km in 10 min (146563 km/h)
🚨 FRAUD DETECTED | Card: CARD_EMMA_005 | Seattle, US → Sydney, AU | Distance: 12051 km in 5 min (144612 km/h)
```

## Performance Characteristics

### Latency
- **End-to-end:** < 1 second typically
- **From transaction arrival to fraud alert:** Near real-time
- **Depends on:** Flink compute pool size, query complexity

### Throughput
- **Handles:** Thousands of transactions per second
- **Scales:** Increase Flink compute pool for higher throughput
- **Efficient:** Self-join is optimized by Flink

### Reliability
- **Checkpointing:** Ensures no data loss
- **Exactly-once:** Kafka guarantees no duplicate alerts
- **Fault-tolerant:** Automatic recovery from failures

## Common Questions

### Q: Does it process historical data?
**A:** Yes! When you first start the query, it processes all existing transactions in the topic (based on your offset settings). Then it continuously processes new transactions.

### Q: What if the Flink job stops?
**A:** When restarted, it resumes from the last checkpoint. No fraud events are lost.

### Q: Can I have multiple consumers?
**A:** Yes! Multiple consumers can read from `bank.fraud.cp.results.v1` independently. Each can use a different consumer group.

### Q: How do I stop fraud alerts?
**A:** Stop the Flink SQL statement in Confluent Cloud. The query stops running, and no more alerts are written.

### Q: Can I modify the query while it's running?
**A:** No. You must stop the current query, modify it, and start a new one.

## Troubleshooting

### No fraud alerts appearing
1. Check Flink job is running
2. Verify transactions are arriving in input topic
3. Load test data with known fraud patterns
4. Check thresholds aren't too strict

### Duplicate fraud alerts
1. Ensure only one Flink job is running
2. Check for multiple INSERT INTO statements
3. Verify consumer group settings

### High latency
1. Increase Flink compute pool size
2. Optimize query (reduce time window)
3. Check for backpressure in metrics

## V2 Improvements

### INTEGER Timestamps
- **V1:** Used ISO 8601 strings (`"2026-04-22T17:40:00Z"`)
- **V2:** Uses INTEGER milliseconds since epoch (`1745625600000`)
- **Benefit:** Native Flink compatibility, no parsing errors

### Business-Readable Output
- **Producer:** `[1/10] Card: CARD_ALICE_001 | Location: New York, US | Coords: (40.7128, -74.0060) | Amount: $45.50`
- **Consumer:** `🚨 FRAUD DETECTED | Card: CARD_DAVID_004 | Miami, US → Tokyo, JP | Distance: 24427 km in 10 min (146563 km/h)`

### Simplified Architecture
- **2 schemas** (down from 6): `card-present-transaction-v2.schema.json`, `fraud-alert-agent.schema.json`
- **3 SQL files** (down from 7): `alter_transactions_table_v2.sql`, `fraud_detection_v2.sql`, `README.md`
- **Dedicated consumer:** `consume_fraud_alerts.py` for fraud alerts only

## Next Steps

Once fraud alerts are flowing to the results topic:
1. ✅ Verify alerts in Confluent Cloud UI (`bank.fraud.cp.results.v1`)
2. ✅ Test with `consume_fraud_alerts.py`
3. ✅ Load test data: `python produce_test_with_current_time.py`
4. ✅ Prepare for Watsonx Orchestrate integration (Part 2)

The `INSERT INTO` statement is the bridge that automatically moves fraud events from detection to action!