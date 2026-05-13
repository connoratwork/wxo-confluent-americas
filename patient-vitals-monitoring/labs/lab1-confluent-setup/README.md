# Lab 1: Complete Confluent Cloud Setup for ICU Vitals Monitoring

**Duration:** 90-120 minutes  
**Difficulty:** Intermediate

## 🎯 What You'll Build

By the end of this lab, you will have a **complete ICU vitals monitoring pipeline** in Confluent Cloud that:

- ingests high-frequency and standard-frequency vitals in real time
- validates healthcare event payloads with Schema Registry
- uses Flink SQL to detect critical patient conditions
- writes alert events to a Kafka topic for downstream consumers and agents

## 🎓 Learning Objectives

You will learn how to:

1. Create and configure Kafka topics for ICU streaming telemetry
2. Register JSON schemas for vitals and alert payloads
3. Create Flink tables for healthcare streams
4. Deploy Flink SQL alert detection logic
5. Verify end-to-end infrastructure before testing with live producer data

## 📋 Prerequisites

- Confluent Cloud account
- Access to the repository root
- Basic understanding of Kafka topics and JSON schemas
- Basic SQL knowledge
- Python 3.9+ for later verification steps

## 🏗️ What You're Building

```text
┌───────────────────────────────────────────────────────────────────────┐
│                          Confluent Cloud                              │
│                                                                       │
│  ┌─────────────────────────────────────────────────────────────────┐  │
│  │ Topic: icu.vitals.critical                                     │  │
│  │ Schema: icu-vitals-critical                                    │  │
│  │ Purpose: ingest high-frequency ICU telemetry                   │  │
│  └──────────────────────────────┬──────────────────────────────────┘  │
│                                 │                                     │
│  ┌──────────────────────────────▼──────────────────────────────────┐  │
│  │ Topic: icu.vitals.standard                                     │  │
│  │ Schema: icu-vitals-standard                                    │  │
│  │ Purpose: ingest standard-frequency vitals                      │  │
│  └──────────────────────────────┬──────────────────────────────────┘  │
│                                 │                                     │
│                                 ▼                                     │
│  ┌─────────────────────────────────────────────────────────────────┐  │
│  │ Flink SQL                                                      │  │
│  │ • tables: icu_vitals_critical, icu_vitals_standard            │  │
│  │ • output table: icu_vitals_alerts                              │  │
│  │ • query: threshold-based vitals alert detection                │  │
│  └──────────────────────────────┬──────────────────────────────────┘  │
│                                 │                                     │
│                                 ▼                                     │
│  ┌─────────────────────────────────────────────────────────────────┐  │
│  │ Topic: icu.vitals.alerts                                       │  │
│  │ Schema: vitals-alert                                           │  │
│  │ Purpose: downstream alert processing                           │  │
│  └─────────────────────────────────────────────────────────────────┘  │
└───────────────────────────────────────────────────────────────────────┘
```

## 🎬 Why This Matters

Clinical monitoring pipelines must move from telemetry to actionable alerting quickly and reliably.

This lab models a practical healthcare streaming workflow:

- ICU devices emit continuous vitals
- Kafka topics separate high-frequency and standard measurements
- Flink SQL identifies abnormal conditions in real time
- alert messages become the contract for downstream decision support and notification systems

---

## 📝 Lab Steps

### Part 1: Environment Setup

#### Step 1.1: Create a Confluent Cloud Environment

1. Sign in to Confluent Cloud
2. Open **Environments**
3. Click **Add environment**
4. Create an environment named `healthcare-vitals-monitoring`

✅ **Checkpoint:** Your environment is visible and active.

---

#### Step 1.2: Create a Kafka Cluster

1. Inside the environment, click **Create cluster**
2. Choose a **Basic** cluster for lab usage
3. Select your preferred cloud and region
4. Name the cluster `healthcare-vitals-cluster`
5. Launch the cluster

✅ **Checkpoint:** Cluster status shows **Running**.

---

#### Step 1.3: Enable Schema Registry

1. Open the **Schema Registry** section in the environment
2. Enable Schema Registry in the same region as your cluster
3. Wait for the service to become available

✅ **Checkpoint:** Schema Registry shows **Enabled**.

---

#### Step 1.4: Create API Keys

You will need credentials for Kafka and Schema Registry.

**Kafka API key**
1. Open your Kafka cluster
2. Go to **API keys**
3. Create a key with access for your applications
4. Save the key and secret

**Schema Registry API key**
1. Go to **Schema Registry**
2. Create API credentials
3. Save the key and secret

✅ **Checkpoint:** You have saved:
- Kafka API key
- Kafka API secret
- Schema Registry API key
- Schema Registry API secret

---

### Part 2: Create Topics

The healthcare project expects the topics defined in [`confluent-healthcare/config/.env.example`](../../../confluent-healthcare/config/.env.example).

#### Step 2.1: Create Critical Vitals Topic

Create a topic named:

```text
icu.vitals.critical
```

Suggested configuration:
- Partitions: `1`
- Default retention is acceptable for the lab

✅ **Checkpoint:** Topic [`icu.vitals.critical`](../../../confluent-healthcare/config/.env.example) exists.

---

#### Step 2.2: Create Standard Vitals Topic

Create a topic named:

```text
icu.vitals.standard
```

Suggested configuration:
- Partitions: `1`

✅ **Checkpoint:** Topic [`icu.vitals.standard`](../../../confluent-healthcare/config/.env.example) exists.

---

#### Step 2.3: Create Alerts Topic

Create a topic named:

```text
icu.vitals.alerts
```

Suggested configuration:
- Partitions: `1`

✅ **Checkpoint:** Topic [`icu.vitals.alerts`](../../../confluent-healthcare/config/.env.example) exists.

---

### Part 3: Register Schemas

Use the schema files in [`confluent-healthcare/schemas/`](../../../confluent-healthcare/schemas/).

#### Step 3.1: Register Critical Vitals Schema

1. Open Schema Registry
2. Add a schema
3. Subject name:
   ```text
   icu.vitals.critical-value
   ```
4. Type: `JSON`
5. Paste the contents from [`confluent-healthcare/schemas/icu-vitals-critical.schema.json`](../../../confluent-healthcare/schemas/icu-vitals-critical.schema.json)

✅ **Checkpoint:** Subject `icu.vitals.critical-value` is registered.

---

#### Step 3.2: Register Standard Vitals Schema

1. Add another schema
2. Subject name:
   ```text
   icu.vitals.standard-value
   ```
3. Type: `JSON`
4. Paste the contents from [`confluent-healthcare/schemas/icu-vitals-standard.schema.json`](../../../confluent-healthcare/schemas/icu-vitals-standard.schema.json)

✅ **Checkpoint:** Subject `icu.vitals.standard-value` is registered.

---

#### Step 3.3: Register Alert Schema

1. Add another schema
2. Subject name:
   ```text
   icu.vitals.alerts-value
   ```
3. Type: `JSON`
4. Paste the contents from [`confluent-healthcare/schemas/vitals-alert.schema.json`](../../../confluent-healthcare/schemas/vitals-alert.schema.json)

✅ **Checkpoint:** Subject `icu.vitals.alerts-value` is registered.

---

### Part 4: Configure Local Environment

Before later labs, prepare your local config file using [`confluent-healthcare/config/.env.example`](../../../confluent-healthcare/config/.env.example).

#### Step 4.1: Copy the Example Environment File

From the repository root:

```bash
cp confluent-healthcare/config/.env.example confluent-healthcare/config/.env
```

#### Step 4.2: Fill in Confluent Settings

Edit [`confluent-healthcare/config/.env`](../../../confluent-healthcare/config/.env) and set:

```env
BOOTSTRAP_SERVERS=pkc-xxxxx.us-east-1.aws.confluent.cloud:9092
SASL_USERNAME=your-kafka-api-key
SASL_PASSWORD=your-kafka-api-secret
SCHEMA_REGISTRY_URL=https://psrc-xxxxx.us-east-1.aws.confluent.cloud
SCHEMA_REGISTRY_API_KEY=your-schema-registry-key
SCHEMA_REGISTRY_API_SECRET=your-schema-registry-secret
CRITICAL_VITALS_TOPIC=icu.vitals.critical
STANDARD_VITALS_TOPIC=icu.vitals.standard
ALERTS_INPUT_TOPIC=icu.vitals.alerts
```

✅ **Checkpoint:** Local environment file contains your Confluent Cloud connection values.

---

### Part 5: Create Flink Tables

Use the healthcare SQL assets from [`confluent-healthcare/sql/flink/`](../../../confluent-healthcare/sql/flink/).

Reference guide: [`confluent-healthcare/sql/flink/EXECUTION_GUIDE.md`](../../../confluent-healthcare/sql/flink/EXECUTION_GUIDE.md)

#### Step 5.1: Create a Flink Compute Pool

1. Open **Flink** in Confluent Cloud
2. Create a compute pool
3. Use the same region as your Kafka cluster
4. Use a small lab-friendly size

✅ **Checkpoint:** The compute pool is running.

---

#### Step 5.2: Create the Critical Vitals Table

1. Open the SQL workspace
2. Open [`confluent-healthcare/sql/flink/01_create_critical_vitals_table.sql`](../../../confluent-healthcare/sql/flink/01_create_critical_vitals_table.sql)
3. Copy the CREATE TABLE statement into the SQL workspace
4. Run it

Then verify:

```sql
DESCRIBE `icu_vitals_critical`;
```

✅ **Checkpoint:** Table `icu_vitals_critical` exists.

---

#### Step 5.3: Create the Standard Vitals Table

1. Open [`confluent-healthcare/sql/flink/02_create_standard_vitals_table.sql`](../../../confluent-healthcare/sql/flink/02_create_standard_vitals_table.sql)
2. Copy the CREATE TABLE statement into the SQL workspace
3. Run it

Then verify:

```sql
DESCRIBE `icu_vitals_standard`;
```

✅ **Checkpoint:** Table `icu_vitals_standard` exists.

---

#### Step 5.4: Create the Alerts Output Table

1. Open [`confluent-healthcare/sql/flink/03_create_alerts_table.sql`](../../../confluent-healthcare/sql/flink/03_create_alerts_table.sql)
2. Run the statement in the Flink SQL workspace

Then verify:

```sql
DESCRIBE `icu_vitals_alerts`;
```

✅ **Checkpoint:** Alerts table exists and maps to topic `icu.vitals.alerts`.

---

### Part 6: Deploy Alert Detection Logic

#### Step 6.1: Run the Alert Detection Query

1. Open [`confluent-healthcare/sql/flink/04_critical_vitals_detection.sql`](../../../confluent-healthcare/sql/flink/04_critical_vitals_detection.sql)
2. Copy the `INSERT INTO` logic into the Flink SQL workspace
3. Run the statement

This query is responsible for detecting threshold breaches such as:
- hypoxemia
- hypotension
- hypertensive crisis
- hyperthermia
- bradypnea and tachypnea
- abnormal heart rate conditions

✅ **Checkpoint:** The statement appears in Flink as **Running**.

---

### Part 7: Verify Infrastructure

#### Step 7.1: Verify Topics

In Confluent Cloud, confirm these topics exist:

- `icu.vitals.critical`
- `icu.vitals.standard`
- `icu.vitals.alerts`

✅ **Checkpoint:** All three topics appear with schemas attached or ready to accept schema-validated data.

---

#### Step 7.2: Verify Schemas

In Schema Registry, confirm these subjects exist:

- `icu.vitals.critical-value`
- `icu.vitals.standard-value`
- `icu.vitals.alerts-value`

✅ **Checkpoint:** All subjects are valid and available to producers and Flink.

---

#### Step 7.3: Verify Flink Objects

In the Flink workspace, run:

```sql
SHOW TABLES;
```

You should see tables including:
- `icu_vitals_critical`
- `icu_vitals_standard`
- `icu_vitals_alerts`

✅ **Checkpoint:** Tables are available and the alert detection statement is still running.

---

## 🎉 Lab Complete!

### What You've Built

You now have a streaming healthcare alerting backbone built on Confluent Cloud:

✅ **Telemetry ingestion**
- topic for critical ICU vitals
- topic for standard ICU vitals

✅ **Schema validation**
- JSON schema enforcement for raw and derived events

✅ **Stream processing**
- Flink tables over vitals streams
- a continuous SQL query that turns raw vitals into alert events

✅ **Downstream readiness**
- alert topic ready for Python consumers and watsonx integration

### What Happens Next

When the producer starts sending data:

1. vitals land in `icu.vitals.critical` and `icu.vitals.standard`
2. Flink evaluates the vitals against healthcare thresholds
3. qualifying conditions generate alert events
4. alerts are written to `icu.vitals.alerts`
5. downstream consumers can validate, display, enrich, or route those alerts

### Next Steps

Continue to [Lab 2: Testing ICU Vitals Scenarios](../lab2-testing-vitals-scenarios/README.md)

---

## 🐛 Troubleshooting

### Topic or Schema Not Found

- verify the topic names use dots, not underscores
- verify schema subjects use the `<topic-name>-value` format
- double-check the healthcare topic names in [`confluent-healthcare/config/.env.example`](../../../confluent-healthcare/config/.env.example)

### Flink Table Creation Fails

- confirm the corresponding Kafka topic already exists
- confirm Schema Registry is enabled
- review naming conventions in [`confluent-healthcare/sql/flink/EXECUTION_GUIDE.md`](../../../confluent-healthcare/sql/flink/EXECUTION_GUIDE.md)

### Statement Won't Run

- verify the compute pool is active
- confirm all prerequisite tables were created first
- ensure the SQL was copied from the correct file in [`confluent-healthcare/sql/flink/`](../../../confluent-healthcare/sql/flink/)

---

## 💡 Best Practices

1. Keep raw vitals topics separate from derived alerts
2. Reuse the repository schema files instead of hand-editing in the UI
3. Match Flink table naming conventions exactly
4. Use the same cloud region for Kafka, Schema Registry, and Flink where possible
5. Verify every checkpoint before moving to live testing

---

## 🔗 Resources

- [Healthcare project overview](../../../confluent-healthcare/README.md)
- [Deployment guide](../../../confluent-healthcare/DEPLOYMENT_GUIDE.md)
- [Flink execution guide](../../../confluent-healthcare/sql/flink/EXECUTION_GUIDE.md)
- [Schema directory](../../../confluent-healthcare/schemas/)
- [Producer configuration reference](../../../confluent-healthcare/producers/README.md)

---

**Ready for Lab 2?** → [Testing ICU Vitals Scenarios](../lab2-testing-vitals-scenarios/README.md)