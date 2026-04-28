# Lab 1: Complete Confluent Cloud Setup for Fraud Detection

**Duration:** 90-120 minutes  
**Difficulty:** Intermediate

## 🎯 What You'll Build

By the end of this lab, you will have a **complete, working fraud detection system** in Confluent Cloud that:
- Ingests card transaction events in real-time
- Detects impossible travel patterns using Flink SQL
- Generates fraud alerts automatically
- Routes alerts to a results topic for downstream processing

## 🎓 Learning Objectives

You will learn how to:
1. Create and configure Kafka topics for streaming data
2. Register JSON schemas for data validation
3. Set up Flink compute pools for stream processing
4. Write Flink SQL queries for fraud detection
5. Configure event-time processing with watermarks
6. Test the complete pipeline end-to-end

## 📋 Prerequisites

- Confluent Cloud account ([Sign up for free trial](https://www.confluent.io/confluent-cloud/tryfree/))
- Basic understanding of:
  - Kafka concepts (topics, producers, consumers)
  - SQL queries (joins, filters, aggregations)
  - JSON data format
- Access to Confluent Cloud UI

## 🏗️ What You're Building

```
┌─────────────────────────────────────────────────────────────────┐
│                      Confluent Cloud                            │
│                                                                 │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  Topic: bank.cp.trans.v2                                 │  │
│  │  Schema: card-present-transaction-v2                     │  │
│  │  Purpose: Ingest card transactions                       │  │
│  └────────────────────┬─────────────────────────────────────┘  │
│                       │                                         │
│                       ▼                                         │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  Flink SQL: Fraud Detection Query                       │  │
│  │  • Self-join on cardHash                                │  │
│  │  • Calculate distance & speed                           │  │
│  │  • Filter: distance > 300km, speed > 800km/h           │  │
│  └────────────────────┬─────────────────────────────────────┘  │
│                       │                                         │
│                       ▼                                         │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  Topic: bank.fraud.cp.results.v1                        │  │
│  │  Schema: fraud-alert-agent                              │  │
│  │  Purpose: Store fraud alerts                            │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

## 🎬 Why This Matters

**Business Problem:** Credit card fraud costs billions annually. One common pattern is **impossible travel** - when a stolen card is used in multiple distant locations within minutes.

**Example Fraud:**
- Card used in Miami at 10:00 AM
- Same card used in Tokyo at 10:10 AM
- Distance: 24,427 km in 10 minutes = 146,563 km/h ⚠️

This is physically impossible and indicates fraud. Your system will detect these patterns in real-time.

---

## 📝 Lab Steps

### Part 1: Environment Setup (15 minutes)

#### Step 1.1: Create Confluent Cloud Environment

**Why:** Environments provide logical isolation for different projects.

1. Sign in to [Confluent Cloud](https://confluent.cloud)
2. Click **"Environments"** in left sidebar
3. Click **"Add environment"**
4. Name: `fraud-detection-prod`
5. Click **"Create"**

✅ **Checkpoint:** You should see your new environment listed.

---

#### Step 1.2: Create Kafka Cluster

**Why:** The cluster hosts your topics and processes streaming data.

1. Inside `fraud-detection-prod` environment, click **"Create cluster"**
2. Select **"Basic"** cluster type (sufficient for learning)
3. Choose your preferred cloud provider and region
4. Name: `fraud-detection-cluster`
5. Click **"Launch cluster"**

⏱️ **Wait:** Cluster creation takes 5-10 minutes.

✅ **Checkpoint:** Cluster status shows "Running" with green indicator.

---

#### Step 1.3: Create API Keys

**Why:** API keys authenticate your applications to Confluent Cloud.

**Kafka API Key:**
1. Go to your hamberger menu → click on **"API keys"** 
![api_keys](./assets/api_keys.png)
2. Click **"Create key"**
![add_apikey](./assets/add_apikey.png)
3. Select my account for api key and click next
![select_account_for_apikey](./assets/select_account_for_apikey.png)
4. Select resource scope for API key → **"Kafka Cluster**
5. Specify Kafka cluster and environment 
![select_resource_kafka_group_for_apikey](./assets/select_resource_kafka_group_for_apikey.png)
6. Add a name and description to help identify this API key in the future.
Name & Description: `fraud-detection-app`
5. Click **"Create Api Key"**
![add_name_discription_for_kafka_key](./assets/add_name_discription_for_kafka_key.png)
6. **⚠️ IMPORTANT:** Download and save the key and secret (you can't retrieve them later)

**Schema Registry API Key:**
1. Go to your hamberger menu → click on **"API keys"** 
![api_keys](./assets/api_keys.png)
2. Click **"Create key"**
![add_apikey](./assets/add_apikey.png)
3. Select my account for api key and click next
![select_account_for_apikey](./assets/select_account_for_apikey.png)
4. Select resource scope for API key → **"Schema Registry**
5. Specify cluster and environment 
![select_resource_sr_group_for_apikey](./assets/select_resource_sr_group_for_apikey.png)
6. Add a name and description to help identify this API key in the future.
Name & Description: `fraud-detection-schema`
5. Click **"Create Api Key"**
![add_name_discription_for_sr_key](./assets/add_name_and_discription_for_sr_key.png)
6. **⚠️ IMPORTANT:** Download and save the key and secret (you can't retrieve them later)

✅ **Checkpoint:** You have 4 values saved:
- Kafka API Key
- Kafka API Secret
- Schema Registry API Key
- Schema Registry API Secret

---

### Part 2: Topic and Schema Setup (20 minutes)

#### Step 2.1: Create Input Topic

**Why:** This topic receives all card transaction events from POS terminals and ATMs.

1. Go inside **Environment** → **Cluster** → **Topics** → **"Create topic"**
![environmet](./assets/environment.png)
![select_cluster](./assets/select_cluster.png)
![click_on_topics](./assets/click_on_topics.png)
![add_topic](./assets/add_topic.png)
2. **Topic name:** `bank.cp.trans.v2`
3. **Partitions:** `1` (sufficient for learning)
4. Click **"Create with defaults"**
![topic_name_partition](./assets/topic_name_partition.png)

**Topic Configuration:**
- Retention: 7 days (default)
- Cleanup policy: delete (default)

✅ **Checkpoint:** Topic `bank.cp.trans.v2` appears in topics list.

---

#### Step 2.2: Create Output Topic

**Why:** This topic stores fraud alerts generated by Flink SQL.

1. Click **"Create topic"**
2. **Topic name:** `bank.fraud.cp.results.v1`
3. **Partitions:** `1`
4. Click **"Create with defaults"**

✅ **Checkpoint:** Topic `bank.fraud.cp.results.v1` appears in topics list.

---

#### Step 2.3: Register Transaction Schema

**Why:** This schema validates that all transaction events have the correct format and data types.

1. Go inside **Environment** → **Cluster** → Go to **"Schema Registry"** 
![Schema Registry](assets/schema_registry.png)
2. Click **"Add Data Contract"**
![add_data_contract](assets/add_data_contract.png)
3. **Subject:** `bank.cp.trans.v2-value`
![name_data_contract](assets/name_data_contract.png)
4. **Schema type:** `JSON`
![select_json_schema](assets/select_json_schema.png)
5. **Schema:** Copy from [`card-present-transaction-v2.schema.json`](../../../confluent-setup/schemas/card-present-transaction-v2.schema.json)

**Key Schema Fields:**
```json
{
  "eventTime": {
    "type": "integer",
    "description": "Milliseconds since epoch"
  },
  "cardHash": {
    "type": "string",
    "description": "Tokenized card identifier"
  },
  "merchantLat": {
    "type": "number",
    "description": "Merchant latitude"
  },
  "merchantLon": {
    "type": "number",
    "description": "Merchant longitude"
  }
}
```

**⚠️ Critical:** `eventTime` must be `"type": "integer"` (not string) for Flink compatibility.

6. Click **"Create"**

✅ **Checkpoint:** Schema `bank.cp.trans.v2-value` shows version 1.

---

#### Step 2.4: Register Fraud Alert Schema

**Why:** This schema validates fraud alerts generated by Flink SQL.

1. Click **"Add Data Contract"**
2. **Subject:** `bank.fraud.cp.results.v1-value`
3. **Schema type:** `JSON`
4. **Schema:** Copy from [`fraud-alert-agent.schema.json`](../../../confluent-setup/schemas/fraud-alert-agent.schema.json)


**Key Schema Fields:**
```json
{
  "cardHash": {
    "type": "string"
  },
  "distanceKm": {
    "type": "number"
  },
  "speedKmh": {
    "type": "number"
  },
  "timeMinutes": {
    "type": "number"
  }
}
```

5. Click **"Create"**

✅ **Checkpoint:** Schema `bank.fraud.cp.results.v1-value` shows version 1.

---

### Part 3: Flink SQL Setup (30 minutes)

#### Step 3.1: Create Flink Compute Pool

**Why:** Flink compute pools provide the processing power to run your fraud detection queries.

1. In your environment, click **"Flink"** → **"Compute pools"**
2. Click **"Create compute pool"**
3. **Name:** `fraud-detection-pool`
4. **Region:** Same as your Kafka cluster
5. **Max CFUs:** `5` (sufficient for learning)
6. Click **"Create"**

⏱️ **Wait:** Pool creation takes 3-5 minutes.

✅ **Checkpoint:** Compute pool status shows "Running".

---

#### Step 3.2: Open Flink SQL Workspace

**Why:** This is where you'll write and run your fraud detection queries.

1. Click **"Flink"** → **"SQL workspace"**
2. Select your compute pool: `fraud-detection-pool`
3. Click **"Open SQL workspace"**

You should see a SQL editor with a catalog of your topics on the left.

---

#### Step 3.3: Verify Topic Table

**Why:** Confluent Cloud automatically creates Flink tables from your topics. Let's verify the structure.

Run this query:
```sql
DESCRIBE `bank.cp.trans.v2`;
```

**Expected Output:**
```
Column Name       Data Type
---------------------------------
key               VARBINARY
accountId         VARCHAR
amount            DOUBLE
authResult        VARCHAR
cardHash          VARCHAR
cardPresent       BOOLEAN
channel           VARCHAR
currency          VARCHAR
eventTime         BIGINT          ← INTEGER from schema
merchantCity      VARCHAR
merchantCountry   VARCHAR
merchantLat       DOUBLE
merchantLon       DOUBLE
...
```

**⚠️ Important:** Notice `eventTime` is `BIGINT` (Flink's integer type). This is why we used `"type": "integer"` in the schema.

✅ **Checkpoint:** Table structure matches expected output.

---

#### Step 3.4: Add Event Time Column

**Why:** Flink needs a TIMESTAMP column for time-based operations. We'll convert the BIGINT `eventTime` to a TIMESTAMP.

Run this query:
```sql
ALTER TABLE `bank.cp.trans.v2` 
ADD `event_ts` AS TO_TIMESTAMP_LTZ(`eventTime`, 3);
```

**What this does:**
- Creates a computed column `event_ts`
- Converts `eventTime` (milliseconds) to TIMESTAMP
- `3` means milliseconds precision

Verify:
```sql
DESCRIBE `bank.cp.trans.v2`;
```

You should now see `event_ts` column with type `TIMESTAMP_LTZ(3)`.

✅ **Checkpoint:** `event_ts` column exists in table description.

---

#### Step 3.5: Add Watermark

**Why:** Watermarks tell Flink how to handle late-arriving events. We allow events up to 2 minutes late.

Run this query:
```sql
ALTER TABLE `bank.cp.trans.v2` 
ADD WATERMARK FOR `event_ts` AS `event_ts` - INTERVAL '2' MINUTE;
```

**What this does:**
- Defines watermark on `event_ts` column
- Allows events up to 2 minutes late
- Events more than 2 minutes late are dropped

Verify:
```sql
SHOW CREATE TABLE `bank.cp.trans.v2`;
```

You should see the watermark definition in the output.

✅ **Checkpoint:** Watermark appears in table definition.

---

#### Step 3.6: Create Fraud Detection Query

**Why:** This is the core of your fraud detection system. It detects impossible travel patterns.

**The Algorithm:**
1. **Self-join** on `cardHash` (same card)
2. **Time window:** Second transaction within 2 hours of first
3. **Calculate distance:** Using Haversine approximation
4. **Calculate speed:** Distance ÷ Time
5. **Filter fraud:** Distance > 300 km AND Speed > 800 km/h

Copy and run this query from `confluent-setup/sql/fraud_detection_v2.sql`:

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
  CAST(
    111 * SQRT(
      POWER(b.merchantLat - a.merchantLat, 2) +
      POWER(b.merchantLon - a.merchantLon, 2)
    ) AS DOUBLE
  ) AS distanceKm,
  CONCAT(a.merchantCity, ', ', a.merchantCountry) AS firstLocation,
  a.transactionId AS firstTransactionId,
  CONCAT(b.merchantCity, ', ', b.merchantCountry) AS secondLocation,
  b.transactionId AS secondTransactionId,
  CAST(
    (
      111 * SQRT(
        POWER(b.merchantLat - a.merchantLat, 2) +
        POWER(b.merchantLon - a.merchantLon, 2)
      )
    ) / (TIMESTAMPDIFF(SECOND, a.event_ts, b.event_ts) / 3600.0) AS DOUBLE
  ) AS speedKmh,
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
  AND (
    111 * SQRT(
      POWER(b.merchantLat - a.merchantLat, 2) +
      POWER(b.merchantLon - a.merchantLon, 2)
    )
  ) > 300  -- Distance threshold: 300 km
  AND (
    (
      111 * SQRT(
        POWER(b.merchantLat - a.merchantLat, 2) +
        POWER(b.merchantLon - a.merchantLon, 2)
      )
    ) / (TIMESTAMPDIFF(SECOND, a.event_ts, b.event_ts) / 3600.0)
  ) > 800;  -- Speed threshold: 800 km/h
```

**Understanding the Query:**

**Self-Join:**
```sql
FROM `bank.cp.trans.v2` a
JOIN `bank.cp.trans.v2` b
  ON a.cardHash = b.cardHash
```
Joins the table with itself to find pairs of transactions for the same card.

**Time Window:**
```sql
AND b.event_ts > a.event_ts
AND b.event_ts <= a.event_ts + INTERVAL '2' HOUR
```
Second transaction must be after first, within 2 hours.

**Distance Calculation:**
```sql
111 * SQRT(
  POWER(b.merchantLat - a.merchantLat, 2) +
  POWER(b.merchantLon - a.merchantLon, 2)
)
```
Haversine approximation: 111 km per degree of lat/lon.

**Speed Calculation:**
```sql
distance / (time_in_seconds / 3600.0)
```
Converts to km/h.

**Fraud Thresholds:**
```sql
distance > 300  -- More than 300 km apart
speed > 800     -- Faster than 800 km/h (impossible)
```

Click **"Run"** to start the query.

✅ **Checkpoint:** Query status shows "Running" in Flink statements list.

---

### Part 4: Verification (15 minutes)

#### Step 4.1: Check Flink Statement Status

**Why:** Verify your fraud detection query is running continuously.

1. Go to **"Flink"** → **"Running statements"**
2. Find your fraud detection query
3. Status should be **"Running"**
4. Check metrics:
   - Records in: 0 (no data sent yet)
   - Records out: 0 (no fraud detected yet)

✅ **Checkpoint:** Statement is running with no errors.

---

#### Step 4.2: Verify Topics in UI

**Why:** Confirm all topics are created and ready.

1. Go to **"Topics"**
2. Verify these topics exist:
   - ✅ `bank.cp.trans.v2`
   - ✅ `bank.fraud.cp.results.v1`

3. Click on each topic and check:
   - Partitions: 1
   - Messages: 0 (no data yet)
   - Schema: Registered

✅ **Checkpoint:** Both topics show correct configuration.

---

#### Step 4.3: Verify Schemas

**Why:** Ensure schemas are properly registered and compatible.

1. Go to **"Schema Registry"** → **"Schemas"**
2. Verify these schemas exist:
   - ✅ `bank.cp.trans.v2-value` (version 1)
   - ✅ `bank.fraud.cp.results.v1-value` (version 1)

3. Click on each schema and verify:
   - Type: JSON
   - Compatibility: BACKWARD (default)
   - No validation errors

✅ **Checkpoint:** Both schemas are registered and valid.

---

## 🎉 Lab Complete!

### What You've Built

You now have a **production-ready fraud detection system** in Confluent Cloud:

✅ **Data Ingestion Layer**
- Topic: `bank.cp.trans.v2`
- Schema: Validates all incoming transactions
- Ready to receive events from POS terminals and ATMs

✅ **Processing Layer**
- Flink SQL query running 24/7
- Detects impossible travel patterns in real-time
- Processes thousands of transactions per second

✅ **Alert Layer**
- Topic: `bank.fraud.cp.results.v1`
- Schema: Validates fraud alerts
- Ready for downstream consumers (notification systems, case management, etc.)

### What Happens Next

When transaction events arrive:
1. **Validation:** Schema Registry validates format
2. **Ingestion:** Events land in `bank.cp.trans.v2` topic
3. **Processing:** Flink SQL continuously analyzes patterns
4. **Detection:** Impossible travel patterns trigger alerts
5. **Output:** Fraud alerts written to `bank.fraud.cp.results.v1`
6. **Action:** Downstream systems consume alerts and take action

### Next Steps

🔜 **Lab 2: Testing Fraud Detection Scenarios**
- Send test transactions
- Trigger fraud alerts
- Verify detection accuracy
- Tune thresholds

---

## 📚 Key Concepts Learned

### 1. Event-Time Processing
- Used `eventTime` (when transaction occurred) not processing time
- Added watermarks to handle late events
- Critical for accurate fraud detection

### 2. Stream-Stream Joins
- Self-joined transaction stream with itself
- Found patterns within same data source
- Powerful technique for correlation

### 3. Temporal Windows
- 2-hour window for fraud detection
- Balance between catching fraud and false positives
- Configurable based on business needs

### 4. Schema Evolution
- JSON Schema for validation
- Version control for schema changes
- Backward compatibility ensures no breaking changes

### 5. Continuous Queries
- Flink SQL runs 24/7
- Processes all new events automatically
- No batch jobs or manual triggers needed

---

## 🐛 Troubleshooting

### Query Won't Start

**Error:** "Table not found"
- **Cause:** Topic doesn't exist or isn't visible to Flink
- **Solution:** Verify topic exists in Topics list, refresh SQL workspace

**Error:** "Column not found: event_ts"
- **Cause:** ALTER TABLE statements not run
- **Solution:** Run Step 3.4 and 3.5 again

### Schema Registration Fails

**Error:** "Invalid JSON"
- **Cause:** Syntax error in schema
- **Solution:** Copy schema exactly from repository files

**Error:** "Incompatible schema"
- **Cause:** Trying to update existing schema with breaking change
- **Solution:** Create new schema version or delete old version

### Flink Compute Pool Issues

**Error:** "No compute pools available"
- **Cause:** Pool not created or not running
- **Solution:** Create pool in Step 3.1, wait for "Running" status

---

## 💡 Best Practices

1. **Always use event time** for fraud detection (not processing time)
2. **Set appropriate watermarks** (2 minutes is good default)
3. **Use Schema Registry** to prevent bad data
4. **Monitor Flink metrics** for performance issues
5. **Test with realistic data** before production
6. **Document threshold values** (300 km, 800 km/h) for business review

---

## 🔗 Resources

- [Confluent Cloud Documentation](https://docs.confluent.io/cloud/current/overview.html)
- [Flink SQL Reference](https://docs.confluent.io/cloud/current/flink/reference/overview.html)
- [Schema Registry Guide](https://docs.confluent.io/platform/current/schema-registry/index.html)
- [Project README](../../../README.md)
- [Complete Setup Guide](../../../confluent-setup/COMPLETE_SETUP_GUIDE.md)

---

**Ready for Lab 2?** → [Testing Fraud Detection Scenarios](../lab2-testing-fraud-scenarios/README.md)