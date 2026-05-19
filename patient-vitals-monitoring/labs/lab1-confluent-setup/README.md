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

## 🏗️ Architecture Overview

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
5. Click **Create**

✅ **Checkpoint:** Your environment is visible and active in the environments list.

---

#### Step 1.2: Create a Kafka Cluster

1. Inside the `healthcare-vitals-monitoring`, click **Create cluster**
2. Select **Basic** cluster type (sufficient for learning)
3. Select your preferred cloud and region
4. Name the cluster `healthcare-vitals-cluster`
5. Click **Launch cluster**

✅ **Checkpoint:** Cluster status shows **Running** with a green indicator.

---

#### Step 1.3: Enable Schema Registry

1. Open the **Schema Registry** section in the environment
2. Enable Schema Registry in the same region as your cluster
3. Wait for the service to become available

✅ **Checkpoint:** Schema Registry shows **Enabled**.

---

#### Step 1.4: Create API Keys

You will generate authentication credentials for Kafka and Schema Registry.

**Kafka API key**
1. Go to your **Hamburger** menu on top right corner -> click on **API keys**
![add_api_key](./images_lab1/add_api_key.png)
2. Click **Add key**
3. Add a name and description to help identify this API key in the future. Name & Description **`healthcare-vitals-monitoring`**
4. Select **My Account** and key scope as **Kafka cluster**
5. Specify **Kafka Cluster** and **Environment**
6. Click **Create API Key**
![create_api_key_final](./images_lab1/create_api_key_final.png)
7. IMPORTANT: Download and save the key and secret (you can't retrieve them later)



**Schema Registry API key**
1. Go to your **Hamburger** menu on top right corner -> click on **API keys**
2. Click **Add key**
3. Add a name and description to help identify this API key in the future. Name & Description **`healthcare-vitals-schema`**
4. Select **My Account** and key scope as **Schema Registry**
5. Click **Create API Key**
![schema_registry_key](./images_lab1/schema_registry_key.png)
7. IMPORTANT: Download and save the key and secret (you can't retrieve them later)


#### Step 1.5: Get Connection Endpoints
Retrieve the connection URLs needed for your applications.

**Get Kafka Bootstrap Server URL**
1. Navigate to your **Environment**
2. Go to your **Cluster**
3. Copy the link under **Bootstrap server**
   Example: pkc-xxxxx.us-east-1.aws.confluent.cloud:9092
   ![bootstrap_server_url](./images_lab1/bootstrap_server_url.png)

**Get Schema Registry URL**
1. Navigate to your **Environment**
2. Click on **Schema Registry**
3. Copy the link under **Endpoints**
   Example: https://psrc-xxxxx.us-east-1.aws.confluent.cloud
   ![schema_registry_url](./images_lab1/schema_registry_url.png)


✅ **Checkpoint:** You have saved 6 values:
- Kafka API key
- Kafka API secret
- Schema Registry API key
- Schema Registry API secret
- Kafka Bootstrap Server URL
- Schema Registry URL

Best Practice: Save these in a password manager or secure vault. Never commit them to version control.

---

### Part 2: Create Patient Vitals Topics

#### Step 2.1: Create Critical Vitals Topic

1. Navigate to your **Environment**
   ![environments](./images_lab1/environments.png)

2. Select your **Cluster**
   ![cluster](./images_lab1/cluster.png)
3. Click on **Topics** and click on **Add Topic**
   ![add_topic](./images_lab1/add_topic.png)
4. Enter the name of the topic `icu.vitals.critical`
5. Enter the number of partitions `1`
6. Click on **Create Topic**
7. Click on **Save & create**
   ![create_topic](./images_lab1/create_topic.png)

**Topic Configuration**
   - Retention: 7 days (default)
   - Cleanup Policy: Delete (default)
   
**Now, let's create a Data Contract**

8. Click on **Data Contract** tab
9. Add a JSON schema under the **Values** tab.
10. Copy and paste the schema from the file [`patient-vitals-monitoring/schemas/icu-vitals-critical.schema.json`](../../../patient-vitals-monitoring/schemas/icu-vitals-critical.schema.json) and click on **Save**
   ![data_contract](./images_lab1/data_contract1.png)

Critical: The eventTime must be "type":"integer" (not string) for Flink compatibality.    


✅ **Checkpoint:** Topic [`icu.vitals.critical`](../../../patient-vitals-monitoring/config/.env.example) exists. Data Contract with Subject `icu.vitals.critical-value` is registered.
---

#### Step 2.2: Create Standard Vitals Topic

1. Create a topic named:`icu.vitals.standard` following the steps outlined above for the `icu.vitals.critical` topic.
2. For the **Data Contract**, copy and paste the schema from the file [`patient-vitals-monitoring/schemas/icu-vitals-standard.schema.json`](../../../patient-vitals-monitoring/schemas/icu-vitals-standard.schema.json) and click on **Save**


✅ **Checkpoint:** Topic [`icu.vitals.standard`](../../../patient-vitals-monitoring/config/.env.example) exists. Data Contract with Subject `icu.vitals.standard-value` is registered.
---

#### Step 2.3: Create Alerts Topic

1. Create a topic named:`icu.vitals.alerts` following the steps outlined above for the `icu.vitals.critical` topic.
2. For the **Data Contract**, copy and paste the schema from the file [`cpatient-vitals-monitoring/schemas/vitals-alert.schema.json`](../../../patient-vitals-monitoring/schemas/vitals-alert.schema.json) and click on **Save**

✅ **Checkpoint:** Topic [`icu.vitals.alerts`](../../../patient-vitals-monitoring/config/.env.example) exists. Data Contract with Subject `icu.alerts-value` is registered.
---


### Part 4: Configure Local Environment

Before later labs, prepare your local config file using [`patient-vitals-monitoring/config/.env.example`](../../../patient-vitals-monitoring/config/.env.example).

#### Step 4.1: Copy the Example Environment File

From the repository root:

```bash
cp patient-vitals-monitoring/config/.env.example patient-vitals-monitoring/config/.env
```

#### Step 4.2: Fill in Confluent Settings

Edit [`patient-vitals-monitoring/config/.env`](../../../patient-vitals-monitoring/config/.env) and set:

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

Use the healthcare SQL assets from [`patient-vitals-monitoring/sql/flink/`](../../../patient-vitals-monitoring/sql/flink/).

Reference guide: [`patient-vitals-monitoring/sql/flink/EXECUTION_GUIDE.md`](../../../patient-vitals-monitoring/sql/flink/EXECUTION_GUIDE.md)

#### Step 5.1: Create a Flink Compute Pool

1. Open **Flink** in your environment
  ![click_flink](./images_lab1/click_flink.png)
2. Go to **Compute Pools** tab
  ![click_compute_pool](./images_lab1/click_compute_pool.png) 
3. Use the same region as your Kafka cluster
4. Max CFUs: 5 (sufficient for learning)
6. Click **Create compute pool**

✅ **Checkpoint:** The compute pool shows **Running**.

---

#### Step 5.2: Create the Critical Vitals Table

1. Open the SQL workspace
2. Open [`patient-vitals-monitoring/sql/flink/01_create_critical_vitals_table.sql`](../../../patient-vitals-monitoring/sql/flink/01_create_critical_vitals_table.sql)
3. Copy the CREATE TABLE statement into the SQL workspace
4. Run it

Then verify:

```sql
DESCRIBE `icu_vitals_critical`;
```

✅ **Checkpoint:** Table `icu_vitals_critical` exists.

---

#### Step 5.3: Create the Standard Vitals Table

1. Open [`patient-vitals-monitoring/sql/flink/02_create_standard_vitals_table.sql`](../../../patient-vitals-monitoring/sql/flink/02_create_standard_vitals_table.sql)
2. Copy the CREATE TABLE statement into the SQL workspace
3. Run it

Then verify:

```sql
DESCRIBE `icu_vitals_standard`;
```

✅ **Checkpoint:** Table `icu_vitals_standard` exists.

---

#### Step 5.4: Create the Alerts Output Table

1. Open [`patient-vitals-monitoring/sql/flink/03_create_alerts_table.sql`](../../../patient-vitals-monitoring/sql/flink/03_create_alerts_table.sql)
2. Run the statement in the Flink SQL workspace

Then verify:

```sql
DESCRIBE `icu_vitals_alerts`;
```

✅ **Checkpoint:** Alerts table exists and maps to topic `icu.vitals.alerts`.

---

### Part 6: Deploy Alert Detection Logic

#### Step 6.1: Run the Alert Detection Query

1. Open [`patient-vitals-monitoring/sql/flink/04_critical_vitals_detection.sql`](../../../patient-vitals-monitoring/sql/flink/04_critical_vitals_detection.sql)
2. Copy the `INSERT INTO` logic for each query into the Flink SQL workspace as separate queries.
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
- double-check the healthcare topic names in [`patient-vitals-monitoring/config/.env.example`](../../../patient-vitals-monitoring/config/.env.example)

### Flink Table Creation Fails

- confirm the corresponding Kafka topic already exists
- confirm Schema Registry is enabled
- review naming conventions in [`patient-vitals-monitoring/sql/flink/EXECUTION_GUIDE.md`](../../../patient-vitals-monitoring/sql/flink/EXECUTION_GUIDE.md)

### Statement Won't Run

- verify the compute pool is active
- confirm all prerequisite tables were created first
- ensure the SQL was copied from the correct file in [`patient-vitals-monitoring/sql/flink/`](../../../patient-vitals-monitoring/sql/flink/)

---

## 💡 Best Practices

1. Keep raw vitals topics separate from derived alerts
2. Reuse the repository schema files instead of hand-editing in the UI
3. Match Flink table naming conventions exactly
4. Use the same cloud region for Kafka, Schema Registry, and Flink where possible
5. Verify every checkpoint before moving to live testing

---

## 🔗 Resources

- [Healthcare project overview](../../../patient-vitals-monitoring/README.md)
- [Deployment guide](../../../patient-vitals-monitoring/DEPLOYMENT_GUIDE.md)
- [Flink execution guide](../../../patient-vitals-monitoring/sql/flink/EXECUTION_GUIDE.md)
- [Schema directory](../../../patient-vitals-monitoring/schemas/)
- [Producer configuration reference](../../../patient-vitals-monitoring/producers/README.md)

---

**Ready for Lab 2?** → [Testing ICU Vitals Scenarios](../lab2-testing-vitals-scenarios/README.md)