# Lab 2: Testing Fraud Detection Scenarios

## Overview

In Lab 2, you will test the fraud detection pipeline built in Lab 1 by sending realistic transaction data and verifying that the system correctly identifies impossible travel patterns. This lab walks you through configuring Python applications, producing test transactions, and consuming fraud alerts.

This lab provides a complete walkthrough that results in:

- A configured Python environment connected to Confluent Cloud
- Test transactions sent to the input topic with proper formatting
- Fraud alerts consumed and displayed from the output topic
- Verification that the fraud detection logic works correctly

---

## Learning Objectives

By completing this lab, you will learn how to:

- Configure Python applications to connect to Confluent Cloud using API keys
- Send test transactions with proper timestamp formatting to Kafka topics
- Consume and interpret fraud alerts from the results topic
- Analyze fraud detection accuracy and system behavior
- Adjust detection thresholds for different use cases

---

## Prerequisites

Before starting Lab 2, ensure you have completed:

- **[Lab 1](../lab1-confluent-setup/README.md)** - Confluent Cloud setup with running Flink query
- Python 3.8+ installed on your machine
- Terminal/command line access
- Text editor for configuration files

**Time Commitment:** 45-60 minutes | **Difficulty:** Beginner-Intermediate

---

## Architecture Overview

This lab tests the fraud detection pipeline built in Lab 1:

```
┌─────────────────────────────────────────────────────────────────┐
│                    Your Test Workflow                           │
│                                                                 │
│  1. Python Producer                                            │
│     └─> Sends test transactions                               │
│         └─> bank.transactions                                 │
│                                                                 │
│  2. Flink SQL (already running)                               │
│     └─> Detects fraud patterns                                │
│         └─> bank.fraud.transactions                           │
│                                                                 │
│  3. Python Consumer                                            │
│     └─> Reads fraud alerts                                    │
│         └─> Displays results                                   │
└─────────────────────────────────────────────────────────────────┘
```

---

## 📝 Lab Steps

## Step 1: Environment Setup (10 minutes)

### 1.1 Clone Repository (if not done)

```bash
git clone <your-repo-url>
cd confluent-kafka
```

---

### 1.2 Set Up Python Environment

**Why:** Isolate dependencies and avoid conflicts with other Python projects.

```bash
cd consumer-app
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

You should see `(.venv)` in your terminal prompt.

---

### 1.3 Install Dependencies

**Why:** Install Confluent Kafka client and Schema Registry libraries.

```bash
pip install -r requirements.txt
```

**Expected output:**
```
Successfully installed confluent-kafka-2.x.x ...
```

✅ **Checkpoint:** No installation errors.

---

### 1.4 Configure Environment Variables

**Why:** Your applications need credentials to connect to Confluent Cloud.

1. Copy the example file:
```bash
cp .env.example .env
```

2. Edit `.env` with your credentials from Lab 1:

```bash
# Kafka Configuration
KAFKA_BOOTSTRAP_SERVERS=pkc-xxxxx.us-central1.gcp.confluent.cloud:9092
KAFKA_API_KEY=your_kafka_api_key_from_lab1
KAFKA_API_SECRET=your_kafka_api_secret_from_lab1
KAFKA_TOPIC=bank.transactions
KAFKA_GROUP_ID=fraud-test-consumer-group
KAFKA_AUTO_OFFSET_RESET=earliest

# Schema Registry Configuration
SCHEMA_REGISTRY_URL=https://psrc-xxxxx.us-central1.gcp.confluent.cloud
SCHEMA_REGISTRY_API_KEY=your_schema_registry_key_from_lab1
SCHEMA_REGISTRY_API_SECRET=your_schema_registry_secret_from_lab1

# Result Configuration
RESULT_MODE=stdout
RESULT_TOPIC=bank.fraud.transactions
```

**⚠️ Important:** 
- Replace `xxxxx` with your actual values
- Keep API secrets secure (never commit to git)
- Use `bank.transactions` for the topic name

✅ **Checkpoint:** `.env` file contains your actual credentials.

---

## Step 2: Send Test Transactions (15 minutes)

### 2.1 Understand Test Data

**Why:** Know what you're sending before you send it.

View the test data:
```bash
cat ../confluent-setup/data/test_mixed_transactions.csv
```

**Test scenarios included:**

| Card | Scenario | From | To | Time | Distance | Speed | Expected |
|------|----------|------|----|----|----------|-------|----------|
| ALICE | Legitimate | New York | New York | 2 hours | 0 km | 0 km/h | No alert |
| BOB | Legitimate | Boston | Boston | 1 hour | 0 km | 0 km/h | No alert |
| CHARLIE | Legitimate | Chicago | Chicago | 3 hours | 0 km | 0 km/h | No alert |
| DAVID | **FRAUD** | Miami | Tokyo | 10 min | 24,427 km | 146,563 km/h | **Alert!** |
| EMMA | **FRAUD** | Seattle | Sydney | 5 min | 12,051 km | 144,612 km/h | **Alert!** |

**Why these scenarios?**
- **Legitimate:** Same location, reasonable time gaps
- **Fraud:** Impossible distances in short time

---

### 2.2 Send Test Transactions

**Why:** Populate your system with test data to trigger fraud detection.

Run the script that will display the alerts as they are consumed:
```bash
python3 consume_fraud_alerts.py
```

Open up a new terminal and run the producer:
```bash
python3 produce_test_with_current_time.py --csv-file ../confluent-setup/data/test_mixed_transactions.csv
```

**What this does:**
1. Reads CSV file
2. Adjusts timestamps to current time (important for watermarks!)
3. Serializes with Schema Registry
4. Sends to `bank.transactions` topic

**Expected output:**
```
[1/10] Card: CARD_ALICE_001 | Location: New York, US | Coords: (40.7128, -74.0060) | Amount: $45.50
✅ Sent successfully

[2/10] Card: CARD_ALICE_001 | Location: New York, US | Coords: (40.7128, -74.0060) | Amount: $32.00
✅ Sent successfully

...

[9/10] Card: CARD_DAVID_004 | Location: Miami, US | Coords: (25.7617, -80.1918) | Amount: $75.00
✅ Sent successfully

[10/10] Card: CARD_DAVID_004 | Location: Tokyo, JP | Coords: (35.6762, 139.6503) | Amount: $120.00
✅ Sent successfully

========================================
✅ ALL MESSAGES SENT SUCCESSFULLY
========================================
Total messages: 10
Topic: bank.transactions
```

✅ **Checkpoint:** All 10 messages sent successfully.

---

### 2.3 Verify in Confluent Cloud UI

**Why:** Confirm messages arrived in Kafka.

1. Go to Confluent Cloud → **Topics** → `bank.transactions`
2. Click **"Messages"** tab
3. You should see 10 messages
4. Click on a message to view details:
   - Key: `CARD_ALICE_001` (or similar)
   - Value: JSON with transaction details
   - Timestamp: Recent (within last few minutes)

✅ **Checkpoint:** 10 messages visible in topic.

---

## Step 3: Consume Fraud Alerts (15 minutes)

### 3.1 Wait for Processing

**Why:** Flink needs time to process transactions and detect patterns.

⏱️ **Wait 2-3 minutes** for:
- Flink to process transactions
- Watermarks to advance
- Fraud alerts to be generated

You can monitor in Confluent Cloud:
1. Go to **Flink** → **Running statements**
2. Click on your fraud detection query
3. Check metrics:
   - Records in: Should show 10
   - Records out: Should show 2 (fraud alerts)

---

### 3.2 Consume Fraud Alerts

**Why:** Verify your fraud detection system caught the impossible travel patterns.

Navigate back to your terminal where `consumer_fraud_alerts.py` is running:
```bash
python3 consume_fraud_alerts.py
```

**Expected output:**
```
======== FRAUD ALERT CONSUMER STARTED ========
Topic      : bank.fraud.transactions
Group ID   : fraud-alert-consumer-group
Offset Mode: earliest
==============================================

🚨 FRAUD DETECTED | Card: CARD_DAVID_004 | Miami, US → Tokyo, JP | Distance: 24427 km in 10 min (146563 km/h)

🚨 FRAUD DETECTED | Card: CARD_EMMA_005 | Seattle, US → Sydney, AU | Distance: 12051 km in 5 min (144612 km/h)

Waiting for more messages... (Press Ctrl+C to exit)
```

**What you should see:**
- ✅ 2 fraud alerts (DAVID and EMMA)
- ✅ Correct card IDs
- ✅ Correct locations
- ✅ Accurate distance calculations
- ✅ Impossible speeds (>100,000 km/h)

**What you should NOT see:**
- ❌ Alerts for ALICE, BOB, or CHARLIE (legitimate transactions)

Press `Ctrl+C` to stop the consumer.

✅ **Checkpoint:** 2 fraud alerts received, 0 false positives.

---

### 3.3 Analyze Alert Details

**Why:** Understand what information is available for fraud investigation.

Each alert contains:

```json
{
  "cardHash": "CARD_DAVID_004",
  "alertMessage": "FRAUD ALERT: Card used in Miami, US and then Tokyo, JP within 10.0 minutes...",
  "firstLocation": "Miami, US",
  "secondLocation": "Tokyo, JP",
  "firstTransactionId": "TXN-MIAMI-001",
  "secondTransactionId": "TXN-TOKYO-001",
  "distanceKm": 24427.0,
  "timeMinutes": 10.0,
  "speedKmh": 146563.0,
  "detectedAt": "2026-04-26T15:45:00Z"
}
```

**Key fields for investigation:**
- `cardHash`: Which card to block
- `firstLocation` / `secondLocation`: Where fraud occurred
- `distanceKm`: How far apart
- `speedKmh`: How impossible
- `detectedAt`: When detected

---

## Step 4: Verify in Confluent Cloud (10 minutes)

### 4.1 Check Flink Metrics

**Why:** Monitor system performance and processing statistics.

1. Go to **Flink** → **Running statements**
2. Click on your fraud detection query
3. Review metrics:

**Input Metrics:**
- Records in: 10 (all transactions processed)
- Bytes in: ~5 KB
- Records/sec: Varies based on timing

**Output Metrics:**
- Records out: 2 (fraud alerts generated)
- Bytes out: ~1 KB
- Records/sec: Varies

**Performance:**
- Latency: < 1 second (typically)
- Backpressure: None (green)
- Errors: 0

✅ **Checkpoint:** Metrics show 10 in, 2 out, no errors.

---

### 4.2 View Alerts in Topic

**Why:** Verify alerts are stored correctly in Kafka.

1. Go to **Topics** → `bank.fraud.transactions`
2. Click **"Messages"** tab
3. You should see 2 messages
4. Click on each message:
   - Key: Card hash (e.g., `CARD_DAVID_004`)
   - Value: Fraud alert JSON
   - Schema: `fraud-alert-agent` (validated)

✅ **Checkpoint:** 2 fraud alerts in results topic.

---

### 4.3 Check Schema Validation

**Why:** Ensure all messages conform to registered schemas.

1. Go to **Schema Registry** → **Schemas**
2. Click on `bank.fraud.transactions.value`
3. Check **"Usage"** tab:
   - Messages validated: 2
   - Validation errors: 0

✅ **Checkpoint:** All messages passed schema validation.

---

## Step 5: Advanced Testing (Optional, 10 minutes)

### 5.1 Test Edge Cases

**Why:** Understand system behavior at threshold boundaries.

Create a custom CSV with edge cases:

```csv
transactionId,cardHash,accountId,eventTime,amount,currency,merchantId,merchantName,merchantCity,merchantState,merchantCountry,merchantLat,merchantLon,terminalId,posEntryMode,cardPresent,authResult,mcc,channel
txn-edge-1,CARD_EDGE_001,ACC_EDGE,2026-04-26T10:00:00Z,50.00,USD,MERCH_NYC,Store,New York,NY,US,40.7128,-74.0060,TERM_001,CHIP,true,APPROVED,5411,POS
txn-edge-2,CARD_EDGE_001,ACC_EDGE,2026-04-26T10:30:00Z,75.00,USD,MERCH_BOS,Store,Boston,MA,US,42.3601,-71.0589,TERM_002,CHIP,true,APPROVED,5411,POS
```

**Scenario:** New York → Boston in 30 minutes
- Distance: ~306 km (just over 300 km threshold)
- Speed: ~612 km/h (below 800 km/h threshold)
- **Expected:** No alert (speed too low)

Send and verify:
```bash
python3 produce_test_with_current_time.py --csv-file your_edge_case.csv
python3 consume_fraud_alerts.py
```

---

### 5.2 Test Legitimate Travel

**Why:** Verify no false positives for normal travel patterns.

Create legitimate travel CSV:

```csv
transactionId,cardHash,accountId,eventTime,amount,currency,merchantId,merchantName,merchantCity,merchantState,merchantCountry,merchantLat,merchantLon,terminalId,posEntryMode,cardPresent,authResult,mcc,channel
txn-legit-1,CARD_LEGIT_001,ACC_LEGIT,2026-04-26T08:00:00Z,25.00,USD,MERCH_SF,Cafe,San Francisco,CA,US,37.7749,-122.4194,TERM_001,CHIP,true,APPROVED,5812,POS
txn-legit-2,CARD_LEGIT_001,ACC_LEGIT,2026-04-26T11:00:00Z,50.00,USD,MERCH_LA,Restaurant,Los Angeles,CA,US,34.0522,-118.2437,TERM_002,CHIP,true,APPROVED,5812,POS
```

**Scenario:** San Francisco → Los Angeles in 3 hours
- Distance: ~559 km
- Speed: ~186 km/h (reasonable for flight)
- **Expected:** No alert (speed reasonable)

---

## 🎉 Lab Complete!

### What You've Accomplished

✅ **Sent Test Data**
- 10 transactions across 5 cards
- Mix of legitimate and fraudulent patterns
- Proper timestamp formatting

✅ **Verified Fraud Detection**
- 2 fraud alerts generated
- 0 false positives
- Accurate distance and speed calculations

✅ **Monitored System**
- Flink metrics showing healthy processing
- Schema validation working correctly
- End-to-end latency < 1 second

### Key Insights

**Detection Accuracy:**
- ✅ Caught 100% of impossible travel (2/2)
- ✅ No false positives on legitimate transactions (0/8)
- ✅ Accurate calculations (distance, speed, time)

**System Performance:**
- ⚡ Real-time processing (< 1 second latency)
- 📊 Scalable (handles thousands of transactions/sec)
- 🛡️ Reliable (schema validation prevents bad data)

**Business Value:**
- 💰 Prevents fraud losses
- 🚀 Immediate alerts for investigation
- 📈 Scales with transaction volume

---

## 📊 Understanding the Results

### Why DAVID and EMMA Triggered Alerts

**CARD_DAVID_004:**
```
Miami, US (25.76°N, 80.19°W) → Tokyo, JP (35.68°N, 139.65°E)
Distance: 24,427 km
Time: 10 minutes
Speed: 146,563 km/h
```
**Analysis:** Even supersonic jets fly at ~2,000 km/h. This is 73x faster!

**CARD_EMMA_005:**
```
Seattle, US (47.61°N, 122.33°W) → Sydney, AU (33.87°S, 151.21°E)
Distance: 12,051 km
Time: 5 minutes
Speed: 144,612 km/h
```
**Analysis:** 72x faster than supersonic jets. Clearly impossible.

### Why Others Didn't Trigger Alerts

**CARD_ALICE_001, CARD_BOB_002, CARD_CHARLIE_003:**
- Same location for both transactions
- Distance: 0 km
- Speed: 0 km/h
- **Result:** Below 300 km threshold, no alert

---

## 🔧 Tuning Detection Thresholds

### Current Thresholds

```sql
distance > 300  -- km
speed > 800     -- km/h
```

### When to Adjust

**Increase thresholds (fewer alerts):**
- Too many false positives
- Business operates in small geographic area
- High-speed rail or frequent flyers

**Decrease thresholds (more alerts):**
- Missing fraud cases
- Business operates globally
- High-value transactions need extra scrutiny

### How to Adjust

1. Stop current Flink query
2. Edit `confluent-setup/sql/fraud_detection.sql`
3. Change threshold values:
```sql
) > 200  -- Distance threshold: 200 km (was 300)
) > 600;  -- Speed threshold: 600 km/h (was 800)
```
4. Run updated query in Flink SQL workspace

---

## 🐛 Troubleshooting

### No Fraud Alerts Received

**Possible causes:**
1. Flink query not running
2. Timestamps too old (outside watermark window)
3. Test data doesn't meet thresholds

**Solutions:**
```bash
# Check Flink query status
# Confluent Cloud → Flink → Running statements

# Resend with current timestamps
python3 produce_test_with_current_time.py

# Verify thresholds in SQL query
# distance > 300 AND speed > 800
```

### Connection Errors

**Error:** `Failed to connect to broker`

**Solutions:**
1. Check `.env` has correct `KAFKA_BOOTSTRAP_SERVERS`
2. Verify API keys are valid (not expired)
3. Check network connectivity to Confluent Cloud

### Schema Validation Errors

**Error:** `Schema validation failed`

**Solutions:**
1. Verify using correct schema (`bank.transactions.value`)
2. Check `eventTime` is INTEGER (not string)
3. Ensure all required fields are present

### Wrong Number of Alerts

**Too many alerts:**
- Check for duplicate test runs
- Clear results topic: `kafka-console-consumer --delete`
- Verify thresholds aren't too low

**Too few alerts:**
- Check Flink query is running
- Verify test data has fraud scenarios
- Check watermark hasn't dropped events

---

## 💡 Best Practices

1. **Always use current timestamps** when testing
2. **Wait for watermarks** (2-3 minutes) before checking results
3. **Clear topics** between test runs to avoid confusion
4. **Document threshold changes** for audit trail
5. **Test edge cases** to understand system boundaries
6. **Monitor Flink metrics** for performance issues

---

## 📚 What You Learned

### Technical Skills
- ✅ Configuring Kafka producers and consumers
- ✅ Working with Schema Registry
- ✅ Sending events with proper timestamps
- ✅ Consuming and interpreting fraud alerts
- ✅ Monitoring Flink SQL queries

### Business Skills
- ✅ Understanding fraud patterns
- ✅ Interpreting detection results
- ✅ Tuning thresholds for business needs
- ✅ Balancing false positives vs false negatives

### System Design
- ✅ Event-driven architecture
- ✅ Real-time stream processing
- ✅ Schema validation importance
- ✅ Monitoring and observability

---

## 🔗 Resources

- [Confluent Python Client Docs](https://docs.confluent.io/kafka-clients/python/current/overview.html)
- [Schema Registry Serializers](https://docs.confluent.io/platform/current/schema-registry/serdes-develop/index.html)
- [Flink SQL Functions](https://docs.confluent.io/cloud/current/flink/reference/functions/overview.html)
- [Project Documentation](../../../README.md)
- [How Fraud Detection Works](../../../confluent-setup/docs/how_fraud_detection_works.md)

---

## 🎯 Next Steps

### Production Readiness
- [ ] Set up monitoring and alerting
- [ ] Configure consumer groups for high availability
- [ ] Implement dead letter queue handling
- [ ] Add logging and audit trails

### Integration
- [ ] Connect to case management system
- [ ] Integrate with notification service
- [ ] Build fraud investigation dashboard
- [ ] Set up automated card blocking

### Optimization
- [ ] Tune Flink compute pool size
- [ ] Optimize query performance
- [ ] Adjust watermark delays
- [ ] Fine-tune detection thresholds

---

**Ready for Lab 3?** → Watsonx Agent Integration (Coming Soon)

**Questions?** Check the [troubleshooting guide](../../../confluent-setup/docs/lessons_learned.md) or review [how fraud detection works](../../../confluent-setup/docs/how_fraud_detection_works.md).