# Lab 2: Python Consumer Setup

## Objective

In this lab, you will configure and test the Python consumer application that bridges Confluent Cloud and watsonx Orchestrate. You'll set up a Python 3.11 virtual environment, install dependencies, configure connection parameters, and validate that sensor events flow correctly through your Kafka topics.

**Duration:** 20-30 minutes

## What You'll Build

By the end of this lab, you will have:
- A Python 3.11 virtual environment with all required dependencies
- A configured `.env` file with Confluent Cloud credentials
- A working producer that sends test sensor events
- A working consumer that reads anomaly alerts
- Validated message flow through your Kafka topics

## Prerequisites

- Completed Lab 1 (Confluent Cloud setup)
- Python 3.11 installed on your system
- Kafka API key and secret from Lab 1
- Schema Registry API key and secret from Lab 1
- Bootstrap server URL from Lab 1
- Schema Registry URL from Lab 1

## Architecture Context

```
Python Producer → fab.equipment.sensor.events
                         ↓
                  Flink SQL (running)
                         ↓
              fab.maintenance.anomalies ← Python Consumer
```

In this lab, you're testing the data pipeline without watsonx Orchestrate. You'll produce sensor events, let Flink detect anomalies, and consume the resulting alerts.

---

## Step 1: Verify Python Version

### 1.1 Check Your Python Version

Open a terminal and run:

```bash
python3 --version
```

**Expected output:**
```
Python 3.11.x
```

> ⚠️ **Critical:** You must use Python 3.11. The `confluent-kafka` library will fail to install on Python 3.12 or later due to missing binary wheels.

### 1.2 If You Don't Have Python 3.11

**On macOS (using Homebrew):**
```bash
brew install python@3.11
```

**On Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install python3.11 python3.11-venv
```

**On Windows:**
Download Python 3.11 from https://www.python.org/downloads/ and install it.

---

## Step 2: Set Up the Project

### 2.1 Navigate to the Consumer App Directory

```bash
cd semiconductor-predictive-maintenance/consumer-app
```

### 2.2 Create a Python 3.11 Virtual Environment

```bash
python3.11 -m venv venv
```

> 💡 **Why a virtual environment?** This isolates your project dependencies from your system Python, preventing version conflicts.

### 2.3 Activate the Virtual Environment

**On macOS/Linux:**
```bash
source venv/bin/activate
```

**On Windows:**
```bash
venv\Scripts\activate
```

You should see `(venv)` appear at the start of your terminal prompt.

### 2.4 Upgrade pip

```bash
pip install --upgrade pip
```

---

## Step 3: Install Dependencies

### 3.1 Review the Requirements

The `requirements.txt` file contains:

```
confluent-kafka[avro,json,protobuf]==2.8.0
requests==2.32.3
python-dotenv==1.0.1
jsonschema==4.23.0
```

**What each dependency does:**
- `confluent-kafka`: Kafka client library with schema support
- `requests`: HTTP client for calling watsonx Orchestrate APIs
- `python-dotenv`: Loads environment variables from `.env` files
- `jsonschema`: Validates JSON messages against schemas

### 3.2 Install Dependencies

```bash
pip install -r requirements.txt
```

**Expected output:**
```
Collecting confluent-kafka[avro,json,protobuf]==2.8.0
...
Successfully installed confluent-kafka-2.8.0 requests-2.32.3 python-dotenv-1.0.1 jsonschema-4.23.0
```

> ⚠️ **If installation fails:** Ensure you're using Python 3.11. If you see errors about missing compilers or build tools, you're likely on Python 3.12+.

---

## Step 4: Configure Environment Variables

### 4.1 Copy the Example Environment File

```bash
cp .env.example .env
```

### 4.2 Edit the .env File

Open `.env` in your text editor and fill in the values from Lab 1:

```bash
# Confluent Cloud Kafka Configuration
KAFKA_BOOTSTRAP_SERVERS=pkc-xxxxx.us-east-1.aws.confluent.cloud:9092
KAFKA_API_KEY=your-kafka-api-key-from-lab1
KAFKA_API_SECRET=your-kafka-api-secret-from-lab1

# Confluent Cloud Schema Registry Configuration
SCHEMA_REGISTRY_URL=https://psrc-xxxxx.us-east-1.aws.confluent.cloud
SCHEMA_REGISTRY_API_KEY=your-sr-api-key-from-lab1
SCHEMA_REGISTRY_API_SECRET=your-sr-api-secret-from-lab1

# Kafka Topics
SENSOR_EVENTS_TOPIC=fab.equipment.sensor.events
ANOMALY_ALERTS_TOPIC=fab.maintenance.anomalies
AGENT_RESPONSES_TOPIC=fab.maintenance.agent.responses

# Consumer Group ID
CONSUMER_GROUP_ID=semiconductor-maintenance-consumer-group

# watsonx Orchestrate Configuration (leave blank for now)
WXO_INSTANCE_URL=
WXO_API_KEY=
WXO_INSTANCE_CLOUD=ibmcloud
WXO_AGENT_ID_OR_NAME=
WXO_TIMEOUT_SECONDS=30
```

### 4.3 Understanding Each Variable

| Variable | Purpose | Where to Find It |
|----------|---------|------------------|
| `KAFKA_BOOTSTRAP_SERVERS` | Kafka cluster connection endpoint | Lab 1: Cluster overview page |
| `KAFKA_API_KEY` | Kafka authentication key | Lab 1: API keys you created |
| `KAFKA_API_SECRET` | Kafka authentication secret | Lab 1: API keys you created |
| `SCHEMA_REGISTRY_URL` | Schema Registry endpoint | Lab 1: Schema Registry page |
| `SCHEMA_REGISTRY_API_KEY` | Schema Registry auth key | Lab 1: Schema Registry API credentials |
| `SCHEMA_REGISTRY_API_SECRET` | Schema Registry auth secret | Lab 1: Schema Registry API credentials |
| `SENSOR_EVENTS_TOPIC` | Input topic name | Fixed: `fab.equipment.sensor.events` |
| `ANOMALY_ALERTS_TOPIC` | Anomaly topic name | Fixed: `fab.maintenance.anomalies` |
| `AGENT_RESPONSES_TOPIC` | Agent response topic name | Fixed: `fab.maintenance.agent.responses` |
| `CONSUMER_GROUP_ID` | Consumer group identifier | Fixed: `semiconductor-maintenance-consumer-group` |

> 🔒 **Security:** Never commit your `.env` file to version control. It's already listed in `.gitignore`.

---

## Step 5: Test the Producer

### 5.1 Review the Test Data

The test data file `../setup/data/test_equipment_anomalies.csv` contains 12 sensor events with intentional anomalies:

- 6 events with normal readings (within baseline)
- 6 events with anomalous readings (>15% deviation from baseline)

### 5.2 Run the Producer

```bash
python produce_equipment_events.py --csv-file ../setup/data/test_equipment_anomalies.csv
```

**Expected output:**
```
Starting equipment event producer...
Loaded 12 events from ../setup/data/test_equipment_anomalies.csv
Publishing event 1/12: EVENT-001 (TOOL-FAB1-ETCH-001, pump_vibration)
✓ Event published successfully
Publishing event 2/12: EVENT-002 (TOOL-FAB1-ETCH-001, chamber_pressure)
✓ Event published successfully
...
Publishing event 12/12: EVENT-012 (TOOL-FAB1-LITHO-003, cycle_time)
✓ Event published successfully

Summary:
  Total events: 12
  Successfully published: 12
  Failed: 0
```

### 5.3 Verify Events in Confluent Cloud

1. Open your Confluent Cloud console
2. Navigate to your cluster
3. Click **Topics** → `fab.equipment.sensor.events`
4. Click **Messages**
5. You should see 12 new messages

**Sample message:**
```json
{
  "eventId": "EVENT-001",
  "eventType": "SENSOR_READING",
  "eventTime": 1719252000000,
  "fabId": "FAB1",
  "customerSiteId": "SITE-CUSTOMER-001",
  "lineId": "LINE-01",
  "toolId": "TOOL-FAB1-ETCH-001",
  "chamberId": "CHAMBER-A",
  "subsystemId": "VACUUM-PUMP-01",
  "equipmentType": "ETCH",
  "sensorType": "VIBRATION",
  "metricName": "pump_vibration",
  "metricValue": 8.5,
  "metricUnit": "mm/s",
  "operatingState": "RUNNING",
  "baselineValue": 5.0,
  "upperControlLimit": 7.5,
  "lowerControlLimit": 2.5
}
```

---

## Step 6: Verify Flink SQL Processing

### 6.1 Check the Anomalies Topic

1. In Confluent Cloud, navigate to **Topics** → `fab.maintenance.anomalies`
2. Click **Messages**
3. You should see approximately 6 new anomaly alerts (one for each anomalous sensor event)

> 💡 **Why 6 alerts?** The Flink SQL statement filters for deviations >15% from baseline. Only 6 of the 12 test events meet this threshold.

**Sample anomaly alert:**
```json
{
  "alertId": "ALERT-1719252123-TOOL-FAB1-ETCH-001",
  "anomalyType": "VIBRATION_SPIKE",
  "severity": "HIGH",
  "timestamp": "2024-06-24T16:55:23Z",
  "fabId": "FAB1",
  "toolId": "TOOL-FAB1-ETCH-001",
  "chamberId": "CHAMBER-A",
  "subsystemId": "VACUUM-PUMP-01",
  "equipmentType": "ETCH",
  "metricName": "pump_vibration",
  "currentValue": 8.5,
  "baselineValue": 5.0,
  "deviationPercent": 70.0,
  "driftRate": 0.0,
  "anomalyScore": 7.0,
  "estimatedTimeToFailureHours": 12,
  "likelyImpact": "Potential throughput loss or unscheduled downtime",
  "recommendation": "Technician review recommended"
}
```

### 6.2 Understanding the Anomaly Alert

| Field | Meaning |
|-------|---------|
| `anomalyType` | Classified based on metric name (e.g., `pump_vibration` → `VIBRATION_SPIKE`) |
| `severity` | `CRITICAL` (>40%), `HIGH` (>25%), or `MEDIUM` (>15%) |
| `deviationPercent` | How far the current value is from baseline |
| `anomalyScore` | Normalized score (0-10) based on deviation |
| `estimatedTimeToFailureHours` | Rough estimate: 4 hours (CRITICAL), 12 hours (HIGH), 24 hours (MEDIUM) |

---

## Step 7: Test the Consumer

### 7.1 Run the Basic Consumer

In a new terminal window (keep the first terminal open):

```bash
cd semiconductor-predictive-maintenance/consumer-app
source venv/bin/activate
python consume_maintenance_alerts.py
```

**Expected output:**
```
Starting maintenance anomaly alert consumer...
Subscribed to topic: fab.maintenance.anomalies
Consumer group: semiconductor-maintenance-consumer-group
Waiting for messages... (Press Ctrl+C to stop)

[2024-06-24 16:55:30] Received anomaly alert:
  Alert ID: ALERT-1719252123-TOOL-FAB1-ETCH-001
  Tool: TOOL-FAB1-ETCH-001
  Subsystem: VACUUM-PUMP-01
  Anomaly Type: VIBRATION_SPIKE
  Severity: HIGH
  Deviation: 70.0%
  Estimated Time to Failure: 12 hours
  Recommendation: Technician review recommended
```

### 7.2 Replay Events to See Live Processing

In your first terminal (with the producer), run:

```bash
python produce_equipment_events.py --csv-file ../setup/data/test_equipment_anomalies.csv
```

Watch the consumer terminal. You should see new anomaly alerts appear in real time as Flink processes the sensor events.

### 7.3 Stop the Consumer

Press `Ctrl+C` in the consumer terminal.

**Expected output:**
```
^C
Shutting down consumer...
Consumer closed.
```

---

## Step 8: Understanding the Consumer Code

### 8.1 Key Components

The consumer application consists of several Python modules:

| File | Purpose |
|------|---------|
| `consume_maintenance_alerts.py` | Basic consumer that reads and displays anomaly alerts |
| `consume_maintenance_alerts_with_agent.py` | Full consumer that calls watsonx Orchestrate (Lab 4) |
| `orchestrate_client.py` | HTTP client for watsonx Orchestrate API |
| `agent_payload_builder.py` | Builds structured payloads for the agent |
| `agent_response_producer.py` | Publishes agent responses back to Kafka |
| `response_validator.py` | Validates agent responses against JSON schema |

### 8.2 Consumer Configuration

The consumer uses these Kafka settings:

```python
config = {
    'bootstrap.servers': os.getenv('KAFKA_BOOTSTRAP_SERVERS'),
    'security.protocol': 'SASL_SSL',
    'sasl.mechanisms': 'PLAIN',
    'sasl.username': os.getenv('KAFKA_API_KEY'),
    'sasl.password': os.getenv('KAFKA_API_SECRET'),
    'group.id': os.getenv('CONSUMER_GROUP_ID'),
    'auto.offset.reset': 'earliest',
    'enable.auto.commit': True
}
```

**Key settings explained:**
- `security.protocol`: Uses SASL_SSL for secure authentication
- `sasl.mechanisms`: PLAIN username/password authentication
- `group.id`: Consumer group for offset management
- `auto.offset.reset`: Start from earliest message if no offset exists
- `enable.auto.commit`: Automatically commit offsets after processing

---

## Step 9: Validation Checklist

Before proceeding to Lab 3, verify you have completed:

- [ ] Python 3.11 virtual environment created and activated
- [ ] All dependencies installed successfully
- [ ] `.env` file configured with Confluent Cloud credentials
- [ ] Producer successfully published 12 sensor events
- [ ] Flink SQL generated approximately 6 anomaly alerts
- [ ] Consumer successfully read anomaly alerts from Kafka
- [ ] You can replay events and see live processing

---

## Troubleshooting

### confluent-kafka Installation Fails

**Error:** `error: command 'gcc' failed` or `Building wheel for confluent-kafka failed`

**Cause:** You're using Python 3.12+ which doesn't have pre-built wheels for confluent-kafka.

**Solution:**
1. Deactivate your current venv: `deactivate`
2. Delete the venv: `rm -rf venv`
3. Recreate with Python 3.11: `python3.11 -m venv venv`
4. Activate and reinstall: `source venv/bin/activate && pip install -r requirements.txt`

---

### Producer Fails with Authentication Error

**Error:** `%3|1719252000.123|FAIL|rdkafka#producer-1| [thrd:sasl_ssl://pkc-xxxxx.us-east-1.aws.confluent.cloud:9092/bootstrap]: sasl_ssl://pkc-xxxxx.us-east-1.aws.confluent.cloud:9092/bootstrap: Failed to resolve 'pkc-xxxxx.us-east-1.aws.confluent.cloud:9092': nodename nor servname provided, or not known (after 0ms in state CONNECT)`

**Cause:** Invalid bootstrap server URL or network connectivity issue.

**Solution:**
1. Verify `KAFKA_BOOTSTRAP_SERVERS` in `.env` matches your cluster's bootstrap server exactly
2. Ensure you have internet connectivity
3. Check for typos in the URL

---

**Error:** `%3|1719252000.456|FAIL|rdkafka#producer-1| [thrd:sasl_ssl://pkc-xxxxx.us-east-1.aws.confluent.cloud:9092/bootstrap]: sasl_ssl://pkc-xxxxx.us-east-1.aws.confluent.cloud:9092/bootstrap: SASL PLAIN authentication failed: Authentication failed during authentication due to invalid credentials with SASL mechanism PLAIN`

**Cause:** Invalid Kafka API key or secret.

**Solution:**
1. Verify `KAFKA_API_KEY` and `KAFKA_API_SECRET` in `.env` are correct
2. Ensure there are no extra spaces or quotes around the values
3. If you recently rotated keys, update `.env` with the new credentials

---

### Consumer Receives No Messages

**Symptom:** Consumer starts but never displays any messages.

**Possible causes and solutions:**

1. **No messages in topic:**
   - Run the producer again to generate new events
   - Check the topic in Confluent Cloud to verify messages exist

2. **Consumer group offset issue:**
   - The consumer may have already processed all messages
   - Try changing `CONSUMER_GROUP_ID` in `.env` to a new value (e.g., `semiconductor-maintenance-consumer-group-2`)
   - Restart the consumer

3. **Flink SQL not running:**
   - Check Flink workspace in Confluent Cloud
   - Verify your anomaly detection statement status is **Running**
   - If stopped, restart it

---

### Flink SQL Not Generating Anomalies

**Symptom:** Sensor events appear in `fab.equipment.sensor.events` but no anomalies in `fab.maintenance.anomalies`.

**Possible causes:**

1. **Flink statement not running:**
   - Go to Confluent Cloud → Flink → Statements
   - Verify status is **Running**
   - If **Stopped**, click **Resume**

2. **Test data has no anomalies:**
   - The test CSV includes both normal and anomalous events
   - Only events with >15% deviation generate alerts
   - Verify you're using `test_equipment_anomalies.csv` (not a different file)

3. **Schema mismatch:**
   - Verify the Flink SQL column names match the registered schema exactly
   - Common issue: using `detectedAt` instead of `timestamp`

---

## Next Steps

Excellent work! You've validated that sensor events flow through Kafka and Flink generates anomaly alerts correctly.

**Proceed to [Lab 3: watsonx Orchestrate Agent](../lab3-watsonx-orchestrate-agent/README.md)** to create the AI agent that provides intelligent maintenance guidance.

---

## Additional Resources

- [confluent-kafka Python Documentation](https://docs.confluent.io/kafka-clients/python/current/overview.html)
- [Kafka Consumer Configuration](https://docs.confluent.io/platform/current/installation/configuration/consumer-configs.html)
- [Python Virtual Environments](https://docs.python.org/3/tutorial/venv.html)
- [python-dotenv Documentation](https://pypi.org/project/python-dotenv/)