# Lab 2: Testing ICU Vitals Scenarios

**Duration:** 45-60 minutes  
**Difficulty:** Beginner-Intermediate

## 🎯 What You'll Accomplish

By the end of this lab, you will:

- run the synthetic ICU vitals producer locally
- stream realistic critical and standard vitals into Kafka
- verify that Flink SQL is generating alerts in real time
- consume vitals and alert topics for validation
- understand how patient simulation settings affect alert volume

## 🎓 Learning Objectives

You will learn how to:

1. configure the local healthcare environment for Kafka connectivity
2. run the synthetic vitals producer in a repeatable way
3. inspect topic flow for raw and derived healthcare events
4. validate alert generation behavior using Confluent Cloud and consumer tools
5. tune anomaly and interval settings for different demo scenarios

## 📋 Prerequisites

- ✅ Completed [Lab 1: Complete Confluent Cloud Setup for ICU Vitals Monitoring](../lab1-confluent-setup/README.md)
- Python 3.9+ installed locally
- Repository cloned locally
- [`patient-vitals-monitoring/config/.env`](../../../patient-vitals-monitoring/config/.env) configured with Confluent Cloud credentials

## 🏗️ What You're Testing

```text
┌───────────────────────────────────────────────────────────────────────┐
│                         Test Workflow                                 │
│                                                                       │
│  1. Python Producer                                                   │
│     └─> Sends synthetic ICU vitals                                    │
│         ├─> icu.vitals.critical                                       │
│         └─> icu.vitals.standard                                       │
│                                                                       │
│  2. Flink SQL (already running)                                       │
│     └─> Evaluates thresholds and emits alerts                         │
│         └─> icu.vitals.alerts                                         │
│                                                                       │
│  3. Python Consumers / UI checks                                      │
│     ├─> Inspect raw vitals streams                                    │
│     └─> Verify alert output                                           │
└───────────────────────────────────────────────────────────────────────┘
```

## 🎬 Why This Matters

This lab validates that your healthcare event pipeline is working correctly:

- raw telemetry is being published
- schema-backed data is accepted by Kafka
- Flink SQL sees the events in event time
- threshold breaches become alert messages
- downstream consumers can inspect or process those alerts

---

## 📝 Lab Steps

### Part 1: Local Environment Setup

#### Step 1.1: Install Producer Dependencies

```bash
cd patient-vitals-monitoring/producers
pip install -r requirements.txt
```

✅ **Checkpoint:** Dependencies install without errors.

---

#### Step 1.2: Install Consumer Dependencies

```bash
cd ../consumers
pip install -r requirements.txt
```

✅ **Checkpoint:** Consumer dependencies install successfully.

---

#### Step 1.3: Verify Environment File
1. Navigate to the **patient-vitals-monitoring** directory
2. Copy the example file: 
```bash
cp .env.example .env
```
3. Edit the `.env` file with credentials from Lab1:
````bash
# Kafka Configuration
KAFKA_BOOTSTRAP_SERVERS=pkc-xxxxx.us-central1.gcp.confluent.cloud:9092
KAFKA_API_KEY=your_kafka_api_key_from_lab1
KAFKA_API_SECRET=your_kafka_api_secret_from_lab1
KAFKA_TOPIC=fashion.inventory.events
KAFKA_GROUP_ID=fashion-inventory-consumer-group
KAFKA_AUTO_OFFSET_RESET=earliest

# Schema Registry Configuration
SCHEMA_REGISTRY_URL=https://psrc-xxxxx.us-central1.gcp.confluent.cloud
SCHEMA_REGISTRY_API_KEY=your_schema_registry_key_from_lab1
SCHEMA_REGISTRY_API_SECRET=your_schema_registry_secret_from_lab1

````bash
Also confirm the following producer settings exist:
```env
PRODUCER_INTERVAL_SECONDS=5
PRODUCER_NUM_PATIENTS=10
PRODUCER_ANOMALY_RATE=0.15
```

✅ **Checkpoint:** Environment file is complete and points at your Confluent Cloud cluster.

---

### Part 2: Start the Synthetic Producer

Reference: [`patient-vitals-monitoring/producers/README.md`](../../../patient-vitals-monitoring/producers/README.md)

#### Step 2.1: Launch the Producer

```bash
cd patient-vitals-monitoring/producers
python3 synthetic_vitals_producer.py
```

Expected log patterns include lines such as:

```text
Produced 100 critical vitals, 10 standard vitals
Patient MRN123456 condition changed: normal -> deteriorating
```

The producer simulates:
- **critical vitals**: heart rate, oxygen saturation, blood pressure
- **standard vitals**: temperature, respiratory rate, end-tidal CO2

✅ **Checkpoint:** The producer continuously publishes vitals without connection or schema errors.

---

#### Step 2.2: Understand the Simulation

The producer models multiple patient states:

- **normal**
- **deteriorating**
- **critical**

It also injects anomalies based on configured rates so that Flink SQL can generate alert events.

Important reference: [`patient-vitals-monitoring/producers/README.md`](../../../patient-vitals-monitoring/producers/README.md)

---

### Part 3: Verify in Confluent Cloud UI:

#### Step 3.1: Check Critical Vitals Topic in Confluent Cloud

1. Open Confluent Cloud
2. Navigate to topic `icu.vitals.critical`
3. Open the **Messages** tab
4. You should see messages flowing into the topic
![critical_vitals_producer](./images_lab2/critical_vitals_producer.png)

You should see records with fields like:
- `patientId`
- `encounterId`
- `timestamp`
- `criticalVitals`
- `location`

✅ **Checkpoint:** Messages are flowing into `icu.vitals.critical`.

---

#### Step 3.2: Check Standard Vitals Topic in Confluent Cloud

1. Open topic `icu.vitals.standard`
2. Inspect the messages

You should see fields like:
- `patientId`
- `timestamp`
- `standardVitals.temperature`
- `standardVitals.respiratoryRate`
- `standardVitals.endTidalCO2`

✅ **Checkpoint:** Messages are flowing into `icu.vitals.standard`.

---

#### Step 3.3: Validate with the Generic Consumer

You can also inspect raw telemetry locally using [`patient-vitals-monitoring/consumers/vitals_consumer.py`](../../../patient-vitals-monitoring/consumers/vitals_consumer.py).

Consume standard vitals:

```bash
cd patient-vitals-monitoring/consumers
python3 vitals_consumer.py
```

Consume critical vitals:

```bash
python3 vitals_consumer.py icu.vitals.critical
```

Reference: [`patient-vitals-monitoring/consumers/README.md`](../../../patient-vitals-monitoring/consumers/README.md)

✅ **Checkpoint:** You can view human-readable raw vitals output locally.

---

### Part 4: Verify Flink Alert Generation

#### Step 4.1: Check Flink Statement Metrics

In Confluent Cloud:

1. Open **Flink**
2. Open the running statement created from [`patient-vitals-monitoring/sql/flink/04_critical_vitals_detection.sql`](../../../patient-vitals-monitoring/sql/flink/04_critical_vitals_detection.sql)
3. Review metrics such as:
   - records in
   - records out
   - errors
   - backpressure

As the producer runs, the alert query should process incoming vitals and emit alerts.

✅ **Checkpoint:** The Flink statement is still running and shows output activity.

---

#### Step 4.2: Inspect Alert Messages in Kafka

Open topic:

```text
icu.vitals.alerts
```

Look for alert messages describing conditions such as:
- `CRITICAL HYPOXEMIA`
- `CRITICAL HYPOTENSION`
- `CRITICAL HYPERTENSIVE_CRISIS`
- `HIGH HYPERTHERMIA`
- `HIGH BRADYPNEA`
- `HIGH TACHYPNEA`

✅ **Checkpoint:** Alert records are present in `icu.vitals.alerts`.

---

#### Step 4.3: Use the Alert Topic Check Scripts

The exercise includes utility scripts for alert validation.

Run one or more of these from [`patient-vitals-monitoring/consumers/`](../../../patient-vitals-monitoring/consumers/):

```bash
cd patient-vitals-monitoring/consumers
python3 check_alerts_topic.py
python3 check_icu_alerts.py
```

If you have already configured downstream enrichment later, you may also use:

```bash
python3 check_enriched_topic.py
```

✅ **Checkpoint:** The scripts confirm that alert traffic is reaching Kafka.

---

### Part 5: Tune Simulation Scenarios

#### Step 5.1: Increase Alert Frequency

To stress test alerting, edit [`patient-vitals-monitoring/config/.env`](../../../patient-vitals-monitoring/config/.env) and increase:

```env
PRODUCER_ANOMALY_RATE=0.30
PRODUCER_NUM_PATIENTS=15
```

Then restart the producer:

```bash
cd patient-vitals-monitoring/producers
python3 synthetic_vitals_producer.py
```

Expected effect:
- more deteriorating and critical readings
- higher alert throughput
- more visible results in `icu.vitals.alerts`

---

#### Step 5.2: Slow the Producer for Inspection

Reduce throughput by increasing the interval or reducing patients, for example:

```env
PRODUCER_INTERVAL_SECONDS=8
PRODUCER_NUM_PATIENTS=5
PRODUCER_ANOMALY_RATE=0.05
```

Expected effect:
- easier manual inspection in the UI
- fewer alerts
- clearer understanding of individual patient transitions

✅ **Checkpoint:** You understand how producer settings change downstream behavior.

---

### Part 6: Optional Validation with Topic Utilities

You can also validate topic presence and configuration with helper scripts from [`patient-vitals-monitoring/producers/`](../../../patient-vitals-monitoring/producers/):

```bash
cd patient-vitals-monitoring/producers
python3 check_topic_config.py
python3 check_message_size.py
```

These are useful if you want to confirm:
- topic configuration assumptions
- payload sizing behavior
- readiness for downstream consumers

---

## 🎉 Lab Complete!

### What You've Accomplished

✅ **Generated healthcare telemetry**
- continuous critical vitals stream
- continuous standard vitals stream
- evolving patient conditions over time

✅ **Verified stream processing**
- Flink consumed raw vitals data
- threshold logic generated alert events
- alerts appeared in Kafka for downstream use

✅ **Validated observability**
- topic messages visible in Confluent Cloud
- local consumers could inspect raw vitals
- helper scripts could validate alert topics

### Key Insights

**Pipeline behavior**
- high-frequency telemetry and lower-frequency telemetry can coexist cleanly in separate topics
- Flink SQL can continuously turn raw measurements into operational alerts
- simulation settings strongly influence downstream alert rate

**Demo readiness**
- the output topic `icu.vitals.alerts` is now ready
- the project utilities under [`patient-vitals-monitoring/consumers/`](../../../cpatient-vitals-monitoring/consumers/) help validate each stage of the workflow

---

## 📊 Understanding the Results

### Typical Raw Data

Critical vitals messages usually contain:
- patient identity and encounter
- monitor location
- heart rate
- oxygen saturation
- blood pressure

Standard vitals messages usually contain:
- temperature
- respiratory rate
- end-tidal CO2

### Typical Alert Behavior

The Flink query turns abnormal measurements into alert objects with:
- alert type
- severity
- current value
- threshold value
- location
- patient identifiers

This alert output becomes the contract for the watsonx Orchestrate integration.

---

## 🐛 Troubleshooting

### No Raw Messages in Kafka

- verify the producer is running
- verify [`patient-vitals-monitoring/config/.env`](../../../patient-vitals-monitoring/config/.env) contains valid Kafka credentials
- confirm the topics exist in Confluent Cloud

### Schema Errors from Producer

- confirm all schemas were registered in Lab 1
- verify subject names match the topic names with the `-value` suffix
- confirm the local configuration is pointing to the correct Schema Registry URL

### No Alerts in `icu.vitals.alerts`

- verify the Flink statement is running
- verify the producer is generating anomalous conditions
- raise `PRODUCER_ANOMALY_RATE`
- inspect the query defined in [`patient-vitals-monitoring/sql/flink/04_critical_vitals_detection.sql`](../../../patient-vitals-monitoring/sql/flink/04_critical_vitals_detection.sql)

### Consumer Shows No Messages

- try a new consumer group
- check offset settings
- inspect topic lag in the Confluent Cloud UI
- use the utility scripts in [`patient-vitals-monitoring/consumers/`](../../../patient-vitals-monitoring/consumers/)

---

## 💡 Best Practices

1. Start with default producer settings before tuning
2. Keep one terminal on the producer and another on validation tools
3. Verify raw topics before debugging Flink output
4. Use Confluent Cloud UI and local consumers together
5. Capture a few representative alert examples before moving to Part 2

---

## 🔗 Resources

- [Healthcare producer guide](../../../patient-vitals-monitoring/producers/README.md)
- [Healthcare consumer guide](../../../patient-vitals-monitoring/consumers/README.md)
- [Healthcare deployment guide](../../../patient-vitals-monitoring/DEPLOYMENT_GUIDE.md)
- [Flink execution guide](../../../patient-vitals-monitoring/sql/flink/EXECUTION_GUIDE.md)
- [Healthcare project README](../../../patient-vitals-monitoring/README.md)

---

## 🎯 Next Steps

You now have a functioning raw-to-alert healthcare streaming pipeline.

Continue to [Lab3: watsonx Orchestrate Agent Integration](../../lab32-watsonx-agent-integration/README.md) to enrich alerts with patient context, recommendations, and care team notifications.