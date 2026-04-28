# Lab 1: Hands-On Guide - Confluent Cloud Setup

**Duration:** 90-120 minutes | **Difficulty:** Intermediate

> 💡 **Tip**: Before starting, make sure you've read the [Introduction](./INTRODUCTION.md) to understand what you're building and why.

---

## 📋 Quick Navigation

- [Part 1: Environment Setup (15 min)](#part-1-environment-setup)
- [Part 2: Topic and Schema Setup (20 min)](#part-2-topic-and-schema-setup)
- [Part 3: Flink SQL Setup (30 min)](#part-3-flink-sql-setup)
- [Part 4: Verification (15 min)](#part-4-verification)
- [Troubleshooting](#troubleshooting)

---

## Part 1: Environment Setup

**Time:** 15 minutes | **Goal:** Create your Confluent Cloud workspace

### Step 1.1: Create Confluent Cloud Environment

**What you'll do:** Set up a logical workspace for your fraud detection project.

1. Sign in to [Confluent Cloud](https://confluent.cloud)

2. Click **"Environments"** in the left sidebar

3. Click **"Add environment"**

4. Enter environment name: `fraud-detection-prod`

5. Click **"Create"**

✅ **Checkpoint:** You should see your new environment `fraud-detection-prod` in the environments list.

---

### Step 1.2: Create Kafka Cluster

**What you'll do:** Provision a Kafka cluster to host your streaming data.

1. Inside the `fraud-detection-prod` environment, click **"Create cluster"**

2. Select **"Basic"** cluster type (sufficient for learning)

3. Choose your preferred cloud provider and region

4. Enter cluster name: `fraud-detection-cluster`

5. Click **"Launch cluster"**

⏱️ **Wait Time:** Cluster creation takes 5-10 minutes. You can proceed to read the next steps while waiting.

✅ **Checkpoint:** Cluster status shows **"Running"** with a green indicator.

---

### Step 1.3: Create API Keys

**What you'll do:** Generate authentication credentials for your applications.

#### Kafka API Key

1. Go to your hamburger menu → click on **"API keys"**

   ![API keys](./assets/api_key.png)

2. Click **"Create key"**

   ![Add API Key](./assets/add_apikey.png)

3. Select my account for api key and click next

   ![Select Account for API Key](./assets/select_account_for_apikey.png)

4. Select resource scope for API key → **"Kafka Cluster"**

5. Specify Kafka cluster and environment

   ![Select Resource Kafka Group for API Key](./assets/select_resource_kafka_group_for_apikey.png)

6. Add a name and description to help identify this API key in the future.
   Name & Description: `fraud-detection-app`

7. Click **"Create Api Key"**

   ![Add Name and Description for Kafka Key](./assets/add_name_discription_for_kafka_key.png)

8. **⚠️ IMPORTANT:** Download and save the key and secret (you can't retrieve them later)

#### Schema Registry API Key

1. Go to your hamburger menu → click on **"API keys"**

   ![API keys](./assets/api_key.png)

2. Click **"Create key"**

   ![Add API Key](./assets/add_apikey.png)

3. Select my account for api key and click next

   ![Select Account for API Key](./assets/select_account_for_apikey.png)

4. Select resource scope for API key → **"Schema Registry"**

5. Specify cluster and environment

   ![Select Resource SR Group for API Key](./assets/select_resource_sr_group_for_apikey.png)

6. Add a name and description to help identify this API key in the future.
   Name & Description: `fraud-detection-schema`

7. Click **"Create Api Key"**

   ![Add Name and Description for SR Key](./assets/add_name_and_discription_for_sr_key.png)

8. **⚠️ IMPORTANT:** Download and save the key and secret (you can't retrieve them later)

✅ **Checkpoint:** You have saved 4 values:
- ✅ Kafka API Key
- ✅ Kafka API Secret
- ✅ Schema Registry API Key
- ✅ Schema Registry API Secret

> 💾 **Best Practice:** Store these credentials in a password manager or secure vault. Never commit them to version control.

---

## Part 2: Topic and Schema Setup

**Time:** 20 minutes | **Goal:** Create data streams and validation schemas

### Step 2.1: Create Input Topic

**What you'll do:** Create a topic to receive card transaction events.

1. Go inside **Environment** 

   ![Environment](./assets/environment.png)

2. Select  **Cluster**
   
   ![Select Cluster](./assets/select_cluster.png)

3. Click on **Topics**
   
   ![Click on Topics](./assets/click_on_topics.png)

4. Click on  **"Add Topic"**
   
   ![Add Topic](./assets/add_input_topic.png)

2. **Topic name:** `bank.cp.trans.v2`

3. **Partitions:** `1` (sufficient for learning)

4. Click **"Create with defaults"**

   ![Topic Name and Partition](./assets/topic_name_partition.png)

**Topic Configuration:**
- Retention: 7 days (default)
- Cleanup policy: delete (default)

✅ **Checkpoint:** Topic `bank.cp.trans.v2` appears in your topics list.

---

### Step 2.2: Create Output Topic

**What you'll do:** Create a topic to store fraud alerts.

1. Click **"Create topic"**

   ![Add Topic](./assets/add_input_topic.png)

   ![Topic Name and Partition](./assets/add_output_topic.png)

2. **Topic name:** `bank.fraud.cp.results.v1`

3. **Partitions:** `1`

4. Click **"Create with defaults"**

✅ **Checkpoint:** Topic `bank.fraud.cp.results.v1` appears in your topics list.

---

### Step 2.3: Register Transaction Schema

**What you'll do:** Define the structure for transaction events.

1. Go inside **Environment** → **Cluster** → Go to **"Schema Registry"**

   ![Schema Registry](./assets/schema_registry.png)

2. Click **"Add Data Contract"**

   ![Add Data Contract](./assets/add_data_contract.png)

3. **Subject:** `bank.cp.trans.v2-value`

   ![Name Data Contract](./assets/name_data_contract.png)

4. **Schema type:** `JSON`

   ![Select JSON Schema](./assets/select_json_schema.png)

5. **Schema:** Copy from [`card-present-transaction-v2.schema.json`](../../../confluent-setup/schemas/card-present-transaction-v2.schema.json)

**Key Schema Fields:**
```json
{
  "type": "object",
  "properties": {
    "eventTime": {
      "type": "integer",
      "description": "Transaction timestamp in milliseconds since epoch"
    },
    "cardHash": {
      "type": "string",
      "description": "Tokenized card identifier (PCI compliant)"
    },
    "merchantLat": {
      "type": "number",
      "description": "Merchant location latitude"
    },
    "merchantLon": {
      "type": "number",
      "description": "Merchant location longitude"
    },
    "amount": {
      "type": "number",
      "description": "Transaction amount"
    },
    "merchantCity": {
      "type": "string",
      "description": "Merchant city"
    },
    "merchantCountry": {
      "type": "string",
      "description": "Merchant country"
    }
  }
}
```

> ⚠️ **Critical:** `eventTime` must be `"type": "integer"` (not string) for Flink compatibility.

6. Click **"Create"**

✅ **Checkpoint:** Schema `bank.cp.trans.v2-value` shows version 1.

---

### Step 2.4: Register Fraud Alert Schema

**What you'll do:** Define the structure for fraud alerts.

1. Click **"Add Data Contract"**

   ![Add Data Contract](./assets/add_data_contract.png)

2. **Subject:** `bank.fraud.cp.results.v1-value`

   ![Name Data Contract](./assets/name_data_contract_for_fraud_alert_schema.png)

3. **Schema type:** `JSON`

   ![Select JSON Schema](./assets/select_json_schema_for_fraud_alert.png)

4. **Schema:** Copy from [`fraud-alert-agent.schema.json`](../../../confluent-setup/schemas/fraud-alert-agent.schema.json)

**Key Schema Fields:**
```json
{
  "type": "object",
  "properties": {
    "cardHash": {
      "type": "string",
      "description": "Card identifier"
    },
    "alertMessage": {
      "type": "string",
      "description": "Human-readable fraud alert"
    },
    "distanceKm": {
      "type": "number",
      "description": "Distance between transactions in kilometers"
    },
    "speedKmh": {
      "type": "number",
      "description": "Calculated travel speed in km/h"
    },
    "timeMinutes": {
      "type": "number",
      "description": "Time between transactions in minutes"
    },
    "firstLocation": {
      "type": "string",
      "description": "First transaction location"
    },
    "secondLocation": {
      "type": "string",
      "description": "Second transaction location"
    }
  }
}
```

5. Click **"Create"**

✅ **Checkpoint:** Schema `bank.fraud.cp.results.v1-value` shows version 1.

---

## Part 3: Flink SQL Setup

**Time:** 30 minutes | **Goal:** Configure stream processing for fraud detection

### Step 3.1: Create Flink Compute Pool

**What you'll do:** Provision computing resources for stream processing.

1. In your environment, click **"Flink"** → **"Compute pools"**

2. Click **"Create compute pool"**

3. **Name:** `fraud-detection-pool`

4. **Region:** Same as your Kafka cluster

5. **Max CFUs:** `5` (sufficient for learning)

6. Click **"Create"**

⏱️ **Wait Time:** Pool creation takes 3-5 minutes.

✅ **Checkpoint:** Compute pool status shows **"Running"**.

---

### Step 3.2: Open Flink SQL Workspace

**What you'll do:** Access the SQL editor for writing queries.

1. Click **"Flink"** → **"SQL workspace"**

2. Select your compute pool: `fraud-detection-pool`

3. Click **"Open SQL workspace"**

You should see:
- SQL editor in the center
- Catalog of topics on the left
- Query history on the right

---

### Step 3.3: Verify Topic Table

**What you'll do:** Confirm Flink can see your transaction topic.

Run this query in the SQL workspace:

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
merchantName      VARCHAR
transactionId     VARCHAR
```

> 💡 **Note:** `eventTime` appears as `BIGINT` (Flink's integer type). This is correct!

✅ **Checkpoint:** Table structure matches expected output.

---

### Step 3.4: Add Event Time Column

**What you'll do:** Convert the timestamp to a format Flink can use for time-based operations.

Run this query:

```sql
ALTER TABLE `bank.cp.trans.v2` 
ADD `event_ts` AS TO_TIMESTAMP_LTZ(`eventTime`, 3);
```

**What this does:**
- Creates a computed column `event_ts`
- Converts `eventTime` (milliseconds) to TIMESTAMP
- `3` means milliseconds precision

**Verify:**
```sql
DESCRIBE `bank.cp.trans.v2`;
```

You should now see `event_ts` column with type `TIMESTAMP_LTZ(3)`.

✅ **Checkpoint:** `event_ts` column exists in table description.

---

### Step 3.5: Add Watermark

**What you'll do:** Configure how Flink handles late-arriving events.

Run this query:

```sql
ALTER TABLE `bank.cp.trans.v2` 
ADD WATERMARK FOR `event_ts` AS `event_ts` - INTERVAL '2' MINUTE;
```

**What this does:**
- Defines watermark on `event_ts` column
- Allows events up to 2 minutes late
- Events more than 2 minutes late are dropped

**Verify:**
```sql
SHOW CREATE TABLE `bank.cp.trans.v2`;
```

You should see the watermark definition in the output.

✅ **Checkpoint:** Watermark appears in table definition.

---

### Step 3.6: Create Fraud Detection Query

**What you'll do:** Implement the core fraud detection logic.

**The Algorithm:**
1. **Self-join** on `cardHash` (find pairs of transactions for same card)
2. **Time window:** Second transaction within 2 hours of first
3. **Calculate distance:** Using Haversine approximation (111 km per degree)
4. **Calculate speed:** Distance ÷ Time
5. **Filter fraud:** Distance > 300 km AND Speed > 800 km/h

Copy and run this query from [`fraud_detection_v2.sql`](../../../confluent-setup/sql/fraud_detection_v2.sql):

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

**Understanding Key Parts:**

**Self-Join:**
```sql
FROM `bank.cp.trans.v2` a
JOIN `bank.cp.trans.v2` b
  ON a.cardHash = b.cardHash
```
Finds pairs of transactions for the same card.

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
Haversine approximation: ~111 km per degree of latitude/longitude.

**Speed Calculation:**
```sql
distance / (time_in_seconds / 3600.0)
```
Converts to km/h.

**Fraud Thresholds:**
```sql
distance > 300  -- More than 300 km apart
speed > 800     -- Faster than 800 km/h (impossible for humans)
```

Click **"Run"** to start the query.

✅ **Checkpoint:** Query status shows **"Running"** in Flink statements list.

---

## Part 4: Verification

**Time:** 15 minutes | **Goal:** Confirm everything is working

### Step 4.1: Check Flink Statement Status

1. Go to **"Flink"** → **"Running statements"**

2. Find your fraud detection query

3. Status should be **"Running"**

4. Check metrics:
   - Records in: 0 (no data sent yet)
   - Records out: 0 (no fraud detected yet)

✅ **Checkpoint:** Statement is running with no errors.

---

### Step 4.2: Verify Topics in UI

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

### Step 4.3: Verify Schemas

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

You now have a **production-ready fraud detection system**:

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
- Ready for downstream consumers

### What Happens Next

When transaction events arrive:
1. **Validation:** Schema Registry validates format
2. **Ingestion:** Events land in `bank.cp.trans.v2` topic
3. **Processing:** Flink SQL continuously analyzes patterns
4. **Detection:** Impossible travel patterns trigger alerts
5. **Output:** Fraud alerts written to `bank.fraud.cp.results.v1`
6. **Action:** Downstream systems consume alerts and take action

---

## 🔜 Next Steps

**Lab 2: Testing Fraud Detection Scenarios**
- Send test transactions
- Trigger fraud alerts
- Verify detection accuracy
- Tune thresholds

[Go to Lab 2 →](../lab2-testing-fraud-scenarios/README.md)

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

### API Key Issues

**Error:** "Authentication failed"
- **Cause:** Incorrect API key or secret
- **Solution:** Regenerate API keys and update configuration

---

## 💡 Best Practices

1. **Always use event time** for fraud detection (not processing time)
2. **Set appropriate watermarks** (2 minutes is good default)
3. **Use Schema Registry** to prevent bad data
4. **Monitor Flink metrics** for performance issues
5. **Test with realistic data** before production
6. **Document threshold values** for business review

---

## 🔗 Resources

- [Introduction](./INTRODUCTION.md) - Lab overview and learning objectives
- [Confluent Cloud Documentation](https://docs.confluent.io/cloud/current/overview.html)
- [Flink SQL Reference](https://docs.confluent.io/cloud/current/flink/reference/overview.html)
- [Schema Registry Guide](https://docs.confluent.io/platform/current/schema-registry/index.html)
- [Complete Setup Guide](../../../confluent-setup/COMPLETE_SETUP_GUIDE.md)

---

**Need Help?** Reach out to your instructor or check the [troubleshooting section](#troubleshooting) above.