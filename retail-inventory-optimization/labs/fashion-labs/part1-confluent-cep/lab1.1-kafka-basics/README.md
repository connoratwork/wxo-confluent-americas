# Lab 1.1: Confluent Cloud Setup

## Overview

In Lab 1.1, you will set up a real-time retail inventory velocity detection pipeline using Confluent Cloud. This lab walks you through creating a Kafka cluster, configuring topics with schemas, and deploying a Flink SQL query that detects inventory velocity spikes for fashion products.

This lab provides a complete walkthrough that results in:

- A Confluent Cloud environment with a running Kafka cluster
- Input and output topics with registered JSON schemas
- A Flink compute pool running a velocity anomaly detection query
- API keys for secure access to Kafka and Schema Registry

---

## Learning Objectives

By completing this lab, you will learn how to:

- Create and configure Confluent Cloud environments and Kafka clusters
- Design and register JSON schemas for streaming inventory data
- Set up Flink compute pools for stream processing
- Write Flink SQL queries to detect retail inventory velocity spikes
- Generate and manage API keys for Kafka and Schema Registry

---

## Prerequisites

Before starting Lab 1.1, ensure you have:

- A **Confluent Cloud account** - [Sign up for free trial](https://www.confluent.io/confluent-cloud/tryfree/)
- **VS Code** or another code editor installed
- Basic understanding of SQL (SELECT, WHERE, CASE clauses)
- Familiarity with JSON data structures

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                      Confluent Cloud                            │
│                                                                 │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  Topic: fashion.inventory.events                         │  │
│  │  Schema: fashion-inventory-event                         │  │
│  │  Purpose: Ingest inventory changes                       │  │
│  └────────────────────┬─────────────────────────────────────┘  │
│                       │                                         │
│                       ▼                                         │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  Flink SQL: Velocity Detection Query                    │  │
│  │  • Calculate 7-day baseline velocity                    │  │
│  │  • Compare current vs baseline                          │  │
│  │  • Detect 3x threshold breach                           │  │
│  │  • Calculate hours to stockout                          │  │
│  └────────────────────┬─────────────────────────────────────┘  │
│                       │                                         │
│                       ▼                                         │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  Topic: fashion.velocity.anomalies                      │  │
│  │  Schema: velocity-anomaly-alert                         │  │
│  │  Purpose: Store velocity alerts                         │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

---

## 📝 Lab Steps

## Step 1: Environment Setup

### 1.1 Create Confluent Cloud Environment

**What you'll do:** Set up a logical workspace for your retail inventory optimization project.

1. Sign in to [Confluent Cloud](https://confluent.cloud)
2. Click **"Environments"** in the left sidebar
3. Click **"Add environment"**
4. Name: `fashion-inventory-prod`
5. Click **"Create"**

✅ **Checkpoint:** You should see your new environment `fashion-inventory-prod` in the environments list.

---

### 1.2 Create Kafka Cluster

**What you'll do:** Provision a Kafka cluster to host your streaming inventory data.

1. Inside the `fashion-inventory-prod` environment, click **"Create cluster"**
2. Select **"Basic"** cluster type
3. Choose your preferred cloud provider and region
4. Name: `fashion-inventory-cluster`
5. Click **"Launch cluster"**

✅ **Checkpoint:** Cluster status shows **"Running"** with a green indicator.

---

### 1.3 Create API Keys

**What you'll do:** Generate authentication credentials for your applications.

#### Kafka API Key

1. Open the top-right menu and click **"API keys"**

    ![API keys](./images/api_key.png)

2. Click **"Create key"**

   ![Select Resource Kafka Group for API Key](./images/add_retail_apikey.png)

3. Select **"My Account"** and click **"Next"**

   ![Select Resource Kafka Group for API Key](./images/select_retail_account_for_apikey.png)

4. Select resource scope for API key → **"Kafka Cluster"**
5. Specify the Kafka **Cluster** and **Environment**, then click **"Next"**

   ![Select Resource Kafka Group for API Key](./images/select_retail_resource_kafka_group_for_apikey.png)

6. Add a name and description:
   - Name & Description: `fashion-inventory-app`

7. Click **"Create API Key"**

   ![Add Name and Description for Kafka Key](./images/add_retail_name_discription_for_kafka_key.png)

8. **⚠️ IMPORTANT:** Download and save the key and secret

#### Schema Registry API Key

1. Open the top-right menu and click **"API keys"**
2. Click **"Create key"**
3. Select **"My Account"** and click **"Next"**
4. Select resource scope for API key → **"Schema Registry"**
5. Specify **Environment**, then click **"Next"**

   ![Select Resource Kafka Group for API Key](./images/select_retail_resource_sr_group_for_apikey.png)

6. Add a name and description:
   - Name & Description: `fashion-inventory-schema`
7. Click **"Create API Key"**

   ![Add Name and Description for Kafka Key](./images/add_retail_name_and_discription_for_sr_key.png)

8. **⚠️ IMPORTANT:** Download and save the key and secret

---

### 1.4 Get Connection Endpoints

**What you'll do:** Retrieve the connection URLs needed for your applications.

#### Get Kafka Bootstrap Server

1. Navigate to your **Environment**

2. Go to your **Cluster**

3. Copy the link under **"Bootstrap server"**

   Example: `pkc-xxxxx.us-east-1.aws.confluent.cloud:9092`

   ![get_kafka_bootstrap](./images/get_kafka_bootstrap.png)



#### Get Schema Registry URL

1. Navigate to your **Environment**

2. Click on **"Schema Registry"**

3. Copy the link under **"Endpoints"**

   Example: `https://psrc-xxxxx.us-east-1.aws.confluent.cloud`

   ![get_sr_url](./images/get_sr_url.png)

✅ **Checkpoint:** You have saved 6 values:

- Kafka API Key
- Kafka API Secret
- Schema Registry API Key
- Schema Registry API Secret
- Kafka Bootstrap Server URL
- Schema Registry URL

> 💾 **Best Practice:** Store these credentials securely. Never commit them to version control.

---

## Step 2: Topic and Schema Setup

### 2.1 Create Inventory Event Topic and Register Schema

**What you'll do:** Create a topic to receive inventory events.

1. Go inside your **Environment**

   ![Environment](./images/environment.png)


2. Select your **Cluster**

   ![Select Cluster](./images/select_cluster.png)

3. Click **"Topics"**

   ![Click on Topics](./images/click_on_topics.png)

4. Click **"Add Topic"**

   ![Add Topic](./images/add_input_topic_4.png)

5. **Topic name:** `fashion.inventory.events`

6. **Partitions:** `1`

7. Click **"Create with defaults"**

   ![Name Topic](./images/name_input_topic.png)

**Topic Configuration:**
- Retention: 7 days (default)
- Cleanup policy: delete (default)

Now create a data contract:

8. Select **"Add for topic message values"**

9. Click **"Add Data Contract"**

   ![Add Topic](./images/add_data_contract.png)

10. **Subject:** `fashion.inventory.events-value`

   ![Name Data Contract](./images/name_retail_input_data_contract.png)

11. **Schema type:** `JSON`

   ![Select JSON Schema](./images/select_json_schema_11.png)

12. **Schema:** Copy from [`fashion-inventory-event.schema.json`](../../../../fashion-inventory-setup/schemas/fashion-inventory-event.schema.json)

> ⚠️ **Critical:** `eventTime` must be `"type": "integer"` for Flink compatibility.

13. Click **"Create"**

✅ **Checkpoint:**
- Topic `fashion.inventory.events` appears in your topics list

- Schema `fashion.inventory.events-value` shows version 1

---

### 2.2 Create Output Topic and Register Velocity Alert Schema

**What you'll do:** Create a topic to store velocity anomaly alerts.

1. Click **"Create topic"**

2. **Topic name:** `fashion.velocity.anomalies`

3. **Partitions:** `1`

4. Click **"Create with defaults"**

   ![Add Output Topic](./images/name_output_topic.png)


Now let's Create a Data Contract

5. Select **"Add for topic message values"**

6. Click **"Add Data Contract"**

7. **Subject:** `fashion.velocity.anomalies-value`

   ![Name Data Contract](./images/name_retail_output_data_contract.png)

8. **Schema type:** `JSON`


9. **Schema:** Copy from [`velocity-anomaly-alert.schema.json`](../../../../fashion-inventory-setup/schemas/velocity-anomaly-alert.schema.json)
10. Click **"Create"**

✅ **Checkpoint:**
- Topic `fashion.velocity.anomalies` appears in your topics list
- Schema `fashion.velocity.anomalies-value` shows version 1

---

### 2.3 Create Agent Response Topic and Register Agent Response Schema

**What you'll do:** Create a topic to store watsonx Orchestrate agent responses for downstream review and automation.

1. Click **"Create topic"**
2. **Topic name:** `fashion.agent.responses`
3. **Partitions:** `1`
4. Click **"Create with defaults"**

Now create a data contract:

5. Select **"Add for topic message values"**
6. Click **"Add Data Contract"**
7. **Subject:** `fashion.agent.responses-value`
8. **Schema type:** `JSON`
9. **Schema:** Copy from [`agent-response.schema.json`](../../../../fashion-inventory-setup/schemas/agent-response.schema.json)
10. Click **"Create"**

✅ **Checkpoint:**
- Topic `fashion.agent.responses` appears in your topics list
- Schema `fashion.agent.responses-value` shows version 1

---

## Step 3: Flink SQL Setup

### 3.1 Create Flink Compute Pool

**What you'll do:** Provision computing resources for stream processing.

1. In your environment, click **"Flink"**
2. Go to **"Compute pools"**
3. Click **"Create compute pool"**
4. **Name:** `fashion-velocity-pool`
5. **Region:** Same as your Kafka cluster
6. **Max CFUs:** `10`
7. Click **"Create"**

✅ **Checkpoint:** Compute pool status shows **"Running"**.

---

### 3.2 Open Flink SQL Workspace

**What you'll do:** Access the SQL editor for writing queries.

1. In your environment, click **"Flink"**
2. Go to **"Compute pools"**
3. Select your compute pool: `fashion-velocity-pool`
4. Click **"Open SQL workspace"**

You should see:
- SQL editor in the center
- Catalog of topics on the left
- Query history on the right

---

### 3.3 Verify Topic Table

**What you'll do:** Confirm Flink can see your inventory topic.

Run this query in the SQL workspace:

```sql
DESCRIBE `fashion.inventory.events`;
```

**Expected Output:**

```text
Column Name       Data Type
---------------------------------
key               VARBINARY
eventId           VARCHAR
eventType         VARCHAR
eventTime         BIGINT
storeId           VARCHAR
productId         VARCHAR
sku               VARCHAR
size              VARCHAR
color             VARCHAR
season            VARCHAR
category          VARCHAR
brand             VARCHAR
style             VARCHAR
quantityBefore    INT
quantityAfter     INT
quantityChange    INT
unitPrice         DOUBLE
```

> 💡 **Note:** `eventTime` appears as `BIGINT`, which is correct for the registered integer schema.

✅ **Checkpoint:** Table structure matches expected output.

---

### 3.4 Add Event Time Column

**What you'll do:** Convert the event timestamp to a format Flink can use for time operations.

Run this query:

```sql
ALTER TABLE `fashion.inventory.events`
ADD `event_ts` AS TO_TIMESTAMP_LTZ(`eventTime`, 3);
```

**What this does:**
- Creates a computed column `event_ts`
- Converts `eventTime` (milliseconds) to TIMESTAMP
- `3` means milliseconds precision

**Verify:**

```sql
DESCRIBE `fashion.inventory.events`;
```

You should now see `event_ts` with type `TIMESTAMP_LTZ(3)`.

✅ **Checkpoint:** `event_ts` column exists in table description.

---

### 3.5 Add Watermark

**What you'll do:** Configure how Flink handles late-arriving events.

**Why watermarks are important:**
Watermarks tell Flink when it's safe to process time-based operations. They handle the reality that events may not arrive in perfect time order because of network delays, producer timing differences, or processing lag. Without watermarks, Flink would not know when to advance event-time processing reliably.

**How it works in this inventory lab:**
- We define the watermark on `event_ts`
- `event_ts` is derived from `eventTime`
- We allow events to arrive up to 2 minutes late
- Events arriving within that tolerance are still processed normally
- Events arriving more than 2 minutes behind the current watermark may be treated as late by Flink

This explanation follows the same style used in the root Part 1 Lab 1 setup lab.

Run this query:

```sql
ALTER TABLE `fashion.inventory.events`
MODIFY WATERMARK FOR `event_ts` AS `event_ts` - INTERVAL '2' MINUTE;
```

**What this does:**
- Defines watermark on `event_ts`
- Allows events up to 2 minutes late
- Helps Flink decide when event-time calculations can safely move forward
- Enables time-based stream processing to work correctly

**Verify:**

```sql
SHOW CREATE TABLE `fashion.inventory.events`;
```

You should see the watermark definition in the output.

✅ **Checkpoint:** Watermark appears in table definition.

---

### 3.6 Create Velocity Detection Query

**What you'll do:** Implement the core inventory velocity detection logic.

**The Algorithm:**
1. Read retail inventory sale events
2. Detect significant quantity changes
3. Assign severity based on current quantity change
4. Estimate stockout risk from remaining stock
5. Generate alerts for downstream action

Copy and run this query from [`velocity_anomaly_detection.sql`](../../../../fashion-inventory-setup/sql/velocity_anomaly_detection.sql):

```sql
INSERT INTO `fashion.velocity.anomalies` (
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
    CAST(2.0 AS DOUBLE) as baselineVelocity,
    CAST(ABS(quantityChange) / 2.0 AS DOUBLE) as velocityRatio,
    quantityAfter as currentStock,
    CAST(quantityAfter / NULLIF(ABS(quantityChange), 0) AS INT) as hoursToStockout,
    CAST(quantityAfter * unitPrice AS DOUBLE) as estimatedValue,
    'IMMEDIATE_ACTION_REQUIRED' as recommendation
FROM `fashion.inventory.events`
WHERE eventType = 'SALE'
    AND ABS(quantityChange) >= 5;
```

**Understanding Key Parts:**

**Alert Trigger:**
```sql
WHERE eventType = 'SALE'
  AND ABS(quantityChange) >= 5
```

Only sale events with significant quantity change generate alerts.

**Severity Logic:**
```sql
CASE
    WHEN ABS(quantityChange) > 20 THEN 'CRITICAL'
    WHEN ABS(quantityChange) > 10 THEN 'HIGH'
    ELSE 'MEDIUM'
END
```

Larger quantity drops produce more urgent alerts.

**Velocity Ratio:**
```sql
ABS(quantityChange) / 2.0
```

Compares current sales movement with an assumed baseline of 2 units.

Click **"Run"** to start the query.

✅ **Checkpoint:** Query status shows **"Running"** in Flink statements list.

---

## Step 4: Verification

### 4.1 Check Flink Statement Status

1. Go to **"Flink"** → **"Running statements"**
2. Find your velocity detection query
3. Status should be **"Running"**
4. Check metrics:
   - Records in: 0 (no data sent yet)
   - Records out: 0 (no alerts detected yet)

✅ **Checkpoint:** Statement is running with no errors.

---

### 4.2 Verify Topics in UI

1. Go to **"Topics"**
2. Verify these topics exist:
   - `fashion.inventory.events`
   - `fashion.velocity.anomalies`
   - `fashion.agent.responses`
3. Click on each topic and check:
   - Partitions: 1
   - Messages: 0
   - Schema: Registered

✅ **Checkpoint:** All topics show correct configuration.

---

### 4.3 Verify Schemas

1. Go to **"Schema Registry"** → **"Schemas"**
2. Verify these schemas exist:
   - `fashion.inventory.events-value` (version 1)
   - `fashion.velocity.anomalies-value` (version 1)
   - `fashion.agent.responses-value` (version 1)
3. Click on each schema and verify:
   - Type: JSON
   - Compatibility: BACKWARD (default)
   - No validation errors

✅ **Checkpoint:** All schemas are registered and valid.

---

## 🎉 Lab Complete!

### What You've Built

You now have a **retail inventory velocity detection system**:

✅ **Data Ingestion Layer**
- Topic: `fashion.inventory.events`
- Schema: Validates all incoming inventory events
- Ready to receive store and commerce inventory activity

✅ **Processing Layer**
- Flink SQL query running continuously
- Detects large sales-driven inventory movement
- Produces real-time anomaly alerts

✅ **Alert Layer**
- Topic: `fashion.velocity.anomalies`
- Schema: Validates velocity alerts
- Ready for downstream consumers and automation

### What Happens Next

When inventory events arrive:
1. **Validation:** Schema Registry validates format
2. **Ingestion:** Events land in `fashion.inventory.events`
3. **Processing:** Flink SQL analyzes incoming sales events
4. **Detection:** Significant velocity spikes trigger alerts
5. **Output:** Alerts written to `fashion.velocity.anomalies`
6. **Agent Response:** Optional agent decisions can be written to `fashion.agent.responses`
7. **Action:** Downstream consumers can react with replenishment workflows

---

## 🚀 What Happens After This Lab?

### Lab 1.2: Testing Inventory Velocity Scenarios
- Configure the Python consumer app
- Send realistic inventory event data
- Consume velocity alerts
- Verify end-to-end detection behavior

[Go to Lab 1.2 →](../lab1.2-schema-registry/README.md)

---

## 🔗 Resources

- [Confluent Cloud Documentation](https://docs.confluent.io/cloud/current/overview.html)
- [Flink SQL Reference](https://docs.confluent.io/cloud/current/flink/reference/overview.html)
- [Schema Registry Guide](https://docs.confluent.io/platform/current/schema-registry/index.html)
- [Consumer App README](../../../../fashion-inventory-consumer/README.md)
- [Complete Setup Guide](../../../../fashion-inventory-setup/COMPLETE_SETUP_GUIDE.md)

---
