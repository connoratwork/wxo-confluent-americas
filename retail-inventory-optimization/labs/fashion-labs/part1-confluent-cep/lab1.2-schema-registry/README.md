# Lab 1.2: Testing Inventory Velocity Scenarios

## Overview

In Lab 1.2, you will test the retail inventory velocity detection pipeline built in Lab 1.1 by sending realistic inventory event data and verifying that the system correctly identifies velocity spike scenarios.

This lab provides a complete walkthrough that results in:

- A configured Python environment connected to Confluent Cloud
- Test inventory events sent to the input topic with proper formatting
- Velocity alerts consumed and displayed from the output topic
- Verification that the detection logic works correctly

---

## Learning Objectives

By completing this lab, you will learn how to:

- Configure Python applications to connect to Confluent Cloud using API keys
- Send test inventory events with proper timestamp formatting to Kafka topics
- Consume and interpret velocity alerts from the results topic
- Analyze detection accuracy and system behavior

---

## Prerequisites

Before starting Lab 1.2, ensure you have completed:

- **[Lab 1.1](../lab1.1-kafka-basics/README.md)** - Confluent Cloud setup with running Flink query
- **Prerequisites from the retail main README** - See [Prerequisites](../../../README.md#prerequisites) section for:
  - uv package manager installation
  - Git installation

> [!TIP]
> If you haven't installed uv yet, follow the [Installing uv](../../../README.md#installing-uv) instructions in the retail main README.

---

## Architecture Overview

```text
┌─────────────────────────────────────────────────────────────────┐
│                    Your Test Workflow                           │
│                                                                 │
│  1. Python Producer                                            │
│     └─> Sends test inventory events                           │
│         └─> fashion.inventory.events                          │
│                                                                 │
│  2. Flink SQL (already running)                               │
│     └─> Detects velocity spikes                              │
│         └─> fashion.velocity.anomalies                        │
│                                                                 │
│  3. Python Consumer                                            │
│     └─> Reads velocity alerts                                 │
│         └─> Displays results                                   │
└─────────────────────────────────────────────────────────────────┘
```

---

## Step 1: Environment Setup

> [!NOTE]
> If you've already completed the [Getting Started](../../../README.md#getting-started) section in the retail main README, you can skip to [Step 1.2](#12-configure-environment-variables).

### 1.1 Clone Repository and Install Dependencies

Follow the [Getting Started](../../../README.md#getting-started) instructions in the retail main README:

1. Clone the repository
2. Install dependencies with `uv sync --locked`

This will create a virtual environment and install all required dependencies.

---

### 1.2 Configure Environment Variables

1. Navigate to the `fashion-inventory-consumer` directory:
```bash
cd Retail-Inventory-Optimization/fashion-inventory-consumer
```

2. Copy the example file:

```bash
cp .env.example .env
```

3. Edit `.env` with your credentials from Lab 1.1:

```bash
# Confluent Cloud Kafka Configuration
KAFKA_BOOTSTRAP_SERVERS=pkc-xxxxx.us-east-1.aws.confluent.cloud:9092
KAFKA_API_KEY=your_kafka_api_key_from_lab1
KAFKA_API_SECRET=your_kafka_api_secret_from_lab1

# Kafka Topic Configuration
KAFKA_TOPIC=fashion.inventory.events
KAFKA_GROUP_ID=fashion-inventory-consumer-group
KAFKA_AUTO_OFFSET_RESET=earliest

# Schema Registry Configuration
SCHEMA_REGISTRY_URL=https://psrc-xxxxx.us-east-1.aws.confluent.cloud
SCHEMA_REGISTRY_API_KEY=your_schema_registry_key_from_lab1
SCHEMA_REGISTRY_API_SECRET=your_schema_registry_secret_from_lab1

# Alert Topic Configuration
ALERT_TOPIC=fashion.velocity.anomalies
ALERT_CONSUMER_GROUP_ID=velocity-alert-consumer-group
```

**Where to find each value:**
- `KAFKA_BOOTSTRAP_SERVERS`: [Lab 1.1 → Section 1.4 → Get Connection Endpoints](../lab1.1-kafka-basics/README.md#14-get-connection-endpoints)
- `KAFKA_API_KEY` and `KAFKA_API_SECRET`: [Lab 1.1 → Section 1.3 → Create API Keys](../lab1.1-kafka-basics/README.md#13-create-api-keys)
- `SCHEMA_REGISTRY_URL`: [Lab 1.1 → Section 1.4 → Get Connection Endpoints](../lab1.1-kafka-basics/README.md#14-get-connection-endpoints)
- `SCHEMA_REGISTRY_API_KEY` and `SCHEMA_REGISTRY_API_SECRET`: [Lab 1.1 → Section 1.3 → Create API Keys](../lab1.1-kafka-basics/README.md#13-create-api-keys)


✅ **Checkpoint:** `.env` contains valid Confluent settings.

---

## Step 2: Send Test Inventory Events

### 2.1 Understand Test Data

View the test data:

```bash
cat ../fashion-inventory-setup/data/test_winter_jacket_spike.csv
```

**Test scenarios included:**

| SKU | Scenario | Baseline | Spike | Ratio | Stock | Expected |
|---|---|---:|---:|---:|---:|---|
| JACKET-001-M-BLACK | Normal activity | 2/hr | 2/hr | 1x | 100 | No alert |
| JACKET-001-M-BLACK | Velocity spike | 2/hr | 25/hr | 12.5x | 75 | Alert |
| SWEATER-002-L-GRAY | Normal activity | 1/hr | 1/hr | 1x | 50 | No alert |

---

### 2.2 Start the Alert Consumer

Run the consumer that will display alerts as they are received:

```bash
uv run consume_velocity_alerts.py
```

**Expected startup output:**

```text
========================================
VELOCITY ALERT MONITOR
========================================
Topic      : fashion.velocity.anomalies
Group ID   : velocity-alert-consumer-group
Offset Mode: earliest
========================================
```

Leave this terminal running.

---

### 2.3 Send Test Events

Open a new terminal and run the producer:

```bash
cd Retail-Inventory-Optimization/fashion-inventory-consumer
uv run produce_inventory_events.py --csv-file ../fashion-inventory-setup/data/test_winter_jacket_spike.csv
```

This script:
1. Reads the CSV file
2. Adjusts timestamps to current time
3. Serializes records with Schema Registry
4. Sends events to `fashion.inventory.events`

**Expected output:**

```text
========================================
FASHION INVENTORY PRODUCER
========================================
Producing 25 events to topic: fashion.inventory.events

[1/25] Event: evt-001 | SKU: JACKET-001-M-BLACK | Qty: 100→99 | Store: STORE-NYC-001
✅ Sent successfully

...

[20/25] Event: evt-020 | SKU: JACKET-001-M-BLACK | Qty: 80→75 | Store: STORE-NYC-001
✅ Sent successfully

========================================
PRODUCER COMPLETE
========================================
Messages sent: 25
```

✅ **Checkpoint:** All test events are sent successfully.

---

### 2.4 Verify in Confluent Cloud UI

Confirm messages arrived in Kafka:

1. Go to Confluent Cloud → **Topics** → `fashion.inventory.events`
2. Click **"Messages"** tab
3. You should see produced messages
4. Click on a message to view details:
   - Key: SKU-based key
   - Value: JSON with inventory event details
   - Timestamp: Recent

✅ **Checkpoint:** Inventory events are visible in the topic.

---

## Step 3: Verify Velocity Detection

### 3.1 Wait for Processing

Monitor in Confluent Cloud:
1. Go to **Flink** → **Running statements**
2. Click your velocity detection query
3. Check metrics:
   - Records in: should increase
   - Records out: should increase if alert conditions are met

---

### 3.2 Review Consumer Output

Return to the terminal where `consume_velocity_alerts.py` is running.

**Expected output pattern:**

```text
🚨 VELOCITY SPIKE DETECTED
========================================
Alert ID       : ALERT-1714380930-JACKET-001-M-BLACK
Product        : JACKET-001-M-BLACK
Store          : STORE-NYC-001
Severity       : CRITICAL
Current Velocity: 25.0 units/hour
Baseline       : 2.0 units/hour
Velocity Ratio : 12.5x
Current Stock  : 75 units
Hours to Stockout: 3 hours
Estimated Value: $6,749.25
Recommendation : IMMEDIATE_ACTION_REQUIRED
========================================
```

**Success criteria:**
- ✅ At least one velocity alert appears for the spike scenario
- ✅ Alert shows the correct SKU and store
- ✅ Velocity and stockout-related fields are populated
- ✅ Normal activity should not produce the same high-severity alert pattern

Press `Ctrl+C` to stop the consumer when finished.

---

### 3.3 Verify in Confluent Cloud

1. Go to **Topics** → `fashion.velocity.anomalies`
2. Click **"Messages"** tab
3. You should see alert messages if the Flink query produced output
4. Click on a message to inspect:
   - Alert metadata
   - Product and store identifiers
   - Severity, velocity, and recommendation fields

✅ **Checkpoint:** Velocity alerts are visible in the output topic.

---

## Expected Outcome

Upon successful completion of this lab, you will have:

**Environment Setup**
- Python environment configured locally
- Dependencies installed successfully
- Environment variables configured for Confluent Cloud

**Test Data Sent**
- Inventory test events delivered to Kafka
- Current timestamps used for Flink compatibility
- Input data validated through Schema Registry

**Velocity Detection Verified**
- Velocity anomaly alerts generated for spike scenarios
- Alert payloads available in the consumer and Confluent UI
- End-to-end retail inventory detection flow validated

---

## Understanding the Results

### Why the Jacket Scenario Produces an Alert

**JACKET-001-M-BLACK:**
- Large sale-driven inventory drop
- High current velocity compared to the assumed baseline
- Remaining inventory implies potential stockout risk
- Alert recommendation supports immediate action

### Why Normal Activity May Not Produce a Critical Alert

**Normal inventory movement:**
- Smaller quantity changes
- Lower derived velocity ratio
- Less urgent stockout profile
- Lower or no alert output depending on event values



## Next Steps

**Ready for Part 2?** → [watsonx Orchestrate Agent Integration](../../part2-watsonx-orchestrate/README.md)

---

## 🔗 Resources

- [Confluent Python Client Docs](https://docs.confluent.io/kafka-clients/python/current/overview.html)
- [Schema Registry Serializers](https://docs.confluent.io/platform/current/schema-registry/serdes-develop/index.html)
- [Consumer App README](../../../../fashion-inventory-consumer/README.md)
- [Complete Setup Guide](../../../../fashion-inventory-setup/COMPLETE_SETUP_GUIDE.md)

---
