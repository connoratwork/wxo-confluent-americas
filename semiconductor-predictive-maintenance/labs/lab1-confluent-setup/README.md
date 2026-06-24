# Lab 1: Confluent Cloud Setup

## Objective

In this lab, you will set up the Confluent Cloud infrastructure required for real-time semiconductor equipment monitoring and anomaly detection. You'll create three Kafka topics, register JSON schemas for data contracts, configure a Flink SQL compute pool, and deploy the anomaly detection statement.

**Duration:** 30-45 minutes

## What You'll Build

By the end of this lab, you will have:
- A Confluent Cloud cluster with three Kafka topics
- Three registered JSON schemas in Schema Registry
- A running Flink SQL statement that detects equipment anomalies in real time
- API keys for Kafka and Schema Registry access

## Prerequisites

- Confluent Cloud account (sign up at https://confluent.cloud if needed)
- Access to create clusters and topics
- Basic understanding of Kafka concepts (topics, producers, consumers)

## Architecture Context

```
Sensor Events → fab.equipment.sensor.events
                         ↓
                  Flink SQL Detection
                         ↓
              fab.maintenance.anomalies
```

In this lab, you're building the streaming data foundation. The Flink SQL statement continuously monitors incoming sensor events and generates anomaly alerts when equipment metrics deviate significantly from their baselines.

---

## Step 1: Create a Confluent Cloud Environment and Cluster

### 1.1 Log in to Confluent Cloud

Navigate to https://confluent.cloud and log in with your credentials.

### 1.2 Create or Select an Environment

1. In the left sidebar, click **Environments**
2. Either select an existing environment (such as `default`) or create a new one:
   - Click **+ Add environment**
   - Name: `semiconductor-demo` (or your preferred name)
   - Click **Create**

> ⚠️ **Note:** Environments are logical groupings of clusters. For this demo, you can use the default environment or create a dedicated one.

### 1.3 Create a Kafka Cluster

1. Within your selected environment, click **+ Add cluster**
2. Choose **Basic** cluster type (suitable for demos and development)
3. Select your preferred **cloud provider** and **region**
   - For lowest latency during demos, choose a region close to your location
4. Click **Continue**
5. Name your cluster: `semiconductor-fab-cluster` (or your preferred name)
6. Click **Launch cluster**

Wait 2-3 minutes for the cluster to provision. You'll see a green checkmark when it's ready.

### 1.4 Note Your Cluster Details

Once the cluster is running:
1. Click on your cluster name to open the cluster overview
2. On the right side, note the **Bootstrap server** URL (you'll need this later)
   - Example: `pkc-xxxxx.us-east-1.aws.confluent.cloud:9092`

---

## Step 2: Create Kafka Topics

You'll create three topics to support the data pipeline:
1. `fab.equipment.sensor.events` - Raw sensor data from equipment
2. `fab.maintenance.anomalies` - Detected anomalies (output from Flink SQL)
3. `fab.maintenance.agent.responses` - AI-enriched responses (output from watsonx Orchestrate)

### 2.1 Create the Sensor Events Topic

1. In your cluster, click **Topics** in the left sidebar
2. Click **+ Add topic**
3. Configure the topic:
   - **Topic name:** `fab.equipment.sensor.events`
   - **Partitions:** `6` (allows parallel processing)
   - Click **Create with defaults**

### 2.2 Create the Anomalies Topic

1. Click **+ Add topic** again
2. Configure:
   - **Topic name:** `fab.maintenance.anomalies`
   - **Partitions:** `6`
   - Click **Create with defaults**

### 2.3 Create the Agent Responses Topic

1. Click **+ Add topic** again
2. Configure:
   - **Topic name:** `fab.maintenance.agent.responses`
   - **Partitions:** `6`
   - Click **Create with defaults**

> 💡 **Why 6 partitions?** This provides good parallelism for demo purposes. In production, you'd size partitions based on throughput requirements and consumer parallelism needs.

---

## Step 3: Register JSON Schemas

Schemas enforce data contracts and ensure all producers and consumers agree on message structure. You'll register three schemas corresponding to your three topics.

### 3.1 Navigate to Schema Registry

1. In the left sidebar, click **Schema Registry**
2. If prompted to enable Schema Registry, click **Enable** and select your cloud provider/region
3. Wait for Schema Registry to provision (1-2 minutes)

### 3.2 Register the Equipment Sensor Event Schema

1. Click **+ Add schema**
2. Select **JSON Schema** as the schema type
3. Configure:
   - **Subject name:** `fab.equipment.sensor.events-value`
   - **Schema:** Copy and paste the following JSON schema:

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "title": "SemiconductorEquipmentSensorEvent",
  "description": "Schema for semiconductor equipment sensor events used for real-time anomaly detection and predictive maintenance workflows",
  "type": "object",
  "required": [
    "eventId",
    "eventType",
    "eventTime",
    "fabId",
    "customerSiteId",
    "lineId",
    "toolId",
    "chamberId",
    "subsystemId",
    "equipmentType",
    "sensorType",
    "metricName",
    "metricValue",
    "metricUnit",
    "operatingState",
    "baselineValue",
    "upperControlLimit",
    "lowerControlLimit"
  ],
  "properties": {
    "eventId": {
      "type": "string",
      "description": "Unique identifier for this sensor event"
    },
    "eventType": {
      "type": "string",
      "enum": [
        "SENSOR_READING",
        "STATE_CHANGE",
        "ALARM",
        "MAINTENANCE_EVENT",
        "PROCESS_EVENT"
      ],
      "description": "Type of equipment event"
    },
    "eventTime": {
      "type": "integer",
      "description": "Event timestamp in milliseconds since epoch"
    },
    "fabId": {
      "type": "string",
      "description": "Identifier for the fab where the equipment is installed"
    },
    "customerSiteId": {
      "type": "string",
      "description": "Customer site identifier"
    },
    "lineId": {
      "type": "string",
      "description": "Production line identifier"
    },
    "toolId": {
      "type": "string",
      "description": "Unique identifier for the semiconductor manufacturing tool"
    },
    "chamberId": {
      "type": "string",
      "description": "Processing chamber identifier within the tool"
    },
    "subsystemId": {
      "type": "string",
      "description": "Subsystem identifier such as vacuum pump, RF generator, or thermal control"
    },
    "equipmentType": {
      "type": "string",
      "description": "Equipment type such as etch, deposition, lithography, or metrology"
    },
    "recipeId": {
      "type": "string",
      "description": "Recipe identifier active when the event was generated"
    },
    "processStep": {
      "type": "string",
      "description": "Process step associated with the event"
    },
    "sensorType": {
      "type": "string",
      "enum": [
        "TEMPERATURE",
        "VIBRATION",
        "PRESSURE",
        "FLOW",
        "POWER",
        "THROUGHPUT",
        "CYCLE_TIME",
        "VACUUM",
        "CURRENT",
        "VOLTAGE"
      ],
      "description": "Type of sensor producing the measurement"
    },
    "metricName": {
      "type": "string",
      "description": "Specific metric name such as pump_vibration, chamber_pressure, rf_power, or cycle_time_seconds"
    },
    "metricValue": {
      "type": "number",
      "description": "Observed sensor value"
    },
    "metricUnit": {
      "type": "string",
      "description": "Measurement unit such as C, Pa, mm/s, W, sec, or wafers_per_hour"
    },
    "operatingState": {
      "type": "string",
      "enum": [
        "IDLE",
        "RUNNING",
        "STARTUP",
        "SHUTDOWN",
        "MAINTENANCE",
        "FAULT"
      ],
      "description": "Current operating state of the equipment"
    },
    "maintenanceState": {
      "type": "string",
      "enum": [
        "NORMAL",
        "INSPECTION_DUE",
        "SERVICE_SCHEDULED",
        "UNDER_MAINTENANCE",
        "RETURNED_TO_SERVICE"
      ],
      "description": "Current maintenance lifecycle state"
    },
    "baselineValue": {
      "type": "number",
      "description": "Expected baseline value for this metric under normal operating conditions"
    },
    "upperControlLimit": {
      "type": "number",
      "description": "Upper control limit for the metric"
    },
    "lowerControlLimit": {
      "type": "number",
      "description": "Lower control limit for the metric"
    },
    "alertCode": {
      "type": "string",
      "description": "Optional equipment alert or alarm code associated with the event"
    },
    "severityHint": {
      "type": "string",
      "enum": ["LOW", "MEDIUM", "HIGH", "CRITICAL"],
      "description": "Optional severity hint from the source system"
    },
    "metadata": {
      "type": "object",
      "description": "Additional metadata for the event",
      "additionalProperties": {
        "type": "string"
      }
    }
  },
  "additionalProperties": false
}
```

4. Click **Create**

### 3.3 Register the Maintenance Anomaly Alert Schema

1. Click **+ Add schema** again
2. Select **JSON Schema**
3. Configure:
   - **Subject name:** `fab.maintenance.anomalies-value`
   - **Schema:** Copy and paste the following:

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "title": "MaintenanceAnomalyAlert",
  "description": "Schema for semiconductor equipment maintenance anomaly alerts generated by Flink SQL",
  "type": "object",
  "required": [
    "alertId",
    "anomalyType",
    "severity",
    "timestamp",
    "fabId",
    "toolId",
    "chamberId",
    "subsystemId",
    "equipmentType",
    "metricName",
    "currentValue",
    "baselineValue",
    "deviationPercent",
    "anomalyScore",
    "estimatedTimeToFailureHours",
    "recommendation"
  ],
  "properties": {
    "alertId": {
      "type": "string",
      "description": "Unique alert identifier"
    },
    "anomalyType": {
      "type": "string",
      "enum": ["VIBRATION_SPIKE", "PRESSURE_DRIFT", "TEMPERATURE_EXCURSION", "POWER_INSTABILITY", "PROCESS_DEGRADATION", "MULTI_SIGNAL_DEGRADATION"],
      "description": "Type of anomaly detected"
    },
    "severity": {
      "type": "string",
      "enum": ["CRITICAL", "HIGH", "MEDIUM", "LOW"],
      "description": "Alert severity level"
    },
    "timestamp": {
      "type": "string",
      "description": "Alert generation timestamp in ISO 8601 format"
    },
    "fabId": {
      "type": "string",
      "description": "Fab where anomaly was detected"
    },
    "toolId": {
      "type": "string",
      "description": "Semiconductor tool identifier"
    },
    "chamberId": {
      "type": "string",
      "description": "Processing chamber identifier"
    },
    "subsystemId": {
      "type": "string",
      "description": "Subsystem identifier such as vacuum pump, RF generator, or thermal control"
    },
    "equipmentType": {
      "type": "string",
      "description": "Equipment type such as etch, deposition, lithography, or metrology"
    },
    "metricName": {
      "type": "string",
      "description": "Metric that triggered the anomaly"
    },
    "currentValue": {
      "type": "number",
      "description": "Current observed sensor value"
    },
    "baselineValue": {
      "type": "number",
      "description": "Expected baseline value under normal operating conditions"
    },
    "deviationPercent": {
      "type": "number",
      "description": "Percent deviation from baseline"
    },
    "driftRate": {
      "type": "number",
      "description": "Rate of change for the metric over time"
    },
    "anomalyScore": {
      "type": "number",
      "description": "Calculated anomaly score"
    },
    "estimatedTimeToFailureHours": {
      "type": "integer",
      "description": "Estimated hours until likely failure or required intervention"
    },
    "likelyImpact": {
      "type": "string",
      "description": "Estimated operational impact such as throughput loss or downtime risk"
    },
    "recommendation": {
      "type": "string",
      "description": "Recommended action"
    },
    "metadata": {
      "type": "object",
      "description": "Additional context",
      "additionalProperties": {
        "type": "string"
      }
    }
  },
  "additionalProperties": false
}
```

4. Click **Create**

> ⚠️ **Critical:** Note that the schema uses `timestamp` (not `detectedAt`). Your Flink SQL statement must use the exact same field name, or the statement will fail validation.

### 3.4 Register the Agent Response Schema

1. Click **+ Add schema** again
2. Select **JSON Schema**
3. Configure:
   - **Subject name:** `fab.maintenance.agent.responses-value`
   - **Schema:** Copy and paste the following:

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "title": "MaintenanceAnomalyAgentResponse",
  "description": "Schema for Semiconductor Maintenance Alert Processor agent response from watsonx Orchestrate",
  "type": "object",
  "required": [
    "alertId",
    "toolId",
    "chamberId",
    "subsystemId",
    "anomalyType",
    "severity",
    "maintenanceAnalysis",
    "agentDecision",
    "technicianSummary",
    "explanation"
  ],
  "properties": {
    "alertId": {
      "type": "string",
      "description": "Original alert ID"
    },
    "toolId": {
      "type": "string",
      "description": "Semiconductor tool identifier"
    },
    "chamberId": {
      "type": "string",
      "description": "Processing chamber identifier"
    },
    "subsystemId": {
      "type": "string",
      "description": "Subsystem identifier"
    },
    "anomalyType": {
      "type": "string",
      "description": "Detected anomaly type"
    },
    "severity": {
      "type": "string",
      "description": "Original alert severity"
    },
    "maintenanceAnalysis": {
      "type": "object",
      "required": [
        "baselineValue",
        "currentValue",
        "deviationPercent",
        "anomalyScore",
        "anomalyTrend",
        "likelyFailureMode",
        "operationalRisk"
      ],
      "properties": {
        "baselineValue": {"type": "number"},
        "currentValue": {"type": "number"},
        "deviationPercent": {"type": "number"},
        "anomalyScore": {"type": "number"},
        "anomalyTrend": {"type": "string"},
        "likelyFailureMode": {"type": "string"},
        "operationalRisk": {"type": "string"}
      },
      "additionalProperties": false
    },
    "agentDecision": {
      "type": "object",
      "required": [
        "urgencyLevel",
        "urgencyScore",
        "recommendedActions",
        "downtimeRecommendation",
        "likelyCause",
        "escalationRequired"
      ],
      "properties": {
        "urgencyLevel": {
          "type": "string",
          "enum": ["CRITICAL", "HIGH", "MEDIUM", "LOW"]
        },
        "urgencyScore": {
          "type": "integer",
          "minimum": 0,
          "maximum": 10
        },
        "recommendedActions": {
          "type": "array",
          "items": {"type": "string"}
        },
        "downtimeRecommendation": {
          "type": "string",
          "enum": ["IMMEDIATE_INTERVENTION", "NEXT_PLANNED_DOWNTIME", "MONITOR_ONLY"]
        },
        "likelyCause": {
          "type": "string"
        },
        "escalationRequired": {
          "type": "boolean"
        }
      },
      "additionalProperties": false
    },
    "technicianSummary": {
      "type": "string"
    },
    "explanation": {
      "type": "string"
    }
  },
  "additionalProperties": false
}
```

4. Click **Create**

You should now see three schemas registered in Schema Registry.

---

## Step 4: Create API Keys

You'll need two sets of API keys: one for Kafka access and one for Schema Registry access.

### 4.1 Create Kafka API Key

1. In your cluster, click **API keys** in the left sidebar
2. Click **+ Add key**
3. Select **Global access** (for demo purposes)
   - In production, you'd use more granular ACLs
4. Click **Next**
5. Provide a description: `semiconductor-demo-kafka-key`
6. Click **Create**
7. **Important:** Copy both the **API Key** and **API Secret** immediately
   - Store them securely (you'll need them in Lab 2)
   - You cannot retrieve the secret later

### 4.2 Create Schema Registry API Key

1. Click **Schema Registry** in the left sidebar
2. Click the **API credentials** tab
3. Click **+ Add key**
4. Provide a description: `semiconductor-demo-sr-key`
5. Click **Create**
6. **Important:** Copy both the **API Key** and **API Secret** immediately
   - Store them securely
   - You cannot retrieve the secret later

> 🔒 **Security Note:** Never commit API keys to version control. If you accidentally expose a key, rotate it immediately in the Confluent Cloud console.

---

## Step 5: Set Up Flink SQL

Flink SQL enables real-time stream processing directly within Confluent Cloud. You'll create a compute pool and deploy the anomaly detection statement.

### 5.1 Create a Flink Compute Pool

1. In the left sidebar, click **Flink (preview)** or **Stream Processing**
2. Click **+ Create compute pool**
3. Configure:
   - **Pool name:** `semiconductor-anomaly-detection`
   - **Cloud provider/region:** Same as your Kafka cluster
   - **Max CFUs:** `5` (suitable for demos)
4. Click **Create**

Wait 2-3 minutes for the compute pool to provision.

### 5.2 Open the Flink SQL Workspace

1. Once the compute pool is running, click on it to open the workspace
2. You'll see a SQL editor interface

### 5.3 Deploy the Anomaly Detection Statement

Copy and paste the following Flink SQL statement into the editor:

```sql
INSERT INTO `fab.maintenance.anomalies` (
    `key`,
    `alertId`,
    `anomalyType`,
    `severity`,
    `timestamp`,
    `fabId`,
    `toolId`,
    `chamberId`,
    `subsystemId`,
    `equipmentType`,
    `metricName`,
    `currentValue`,
    `baselineValue`,
    `deviationPercent`,
    `driftRate`,
    `anomalyScore`,
    `estimatedTimeToFailureHours`,
    `likelyImpact`,
    `recommendation`
)
SELECT
    CAST(toolId AS BYTES) AS key,
    CONCAT('ALERT-', CAST(UNIX_TIMESTAMP() AS STRING), '-', toolId) AS alertId,
    CASE
        WHEN metricName = 'pump_vibration' THEN 'VIBRATION_SPIKE'
        WHEN metricName = 'chamber_pressure' THEN 'PRESSURE_DRIFT'
        WHEN metricName = 'chamber_temperature' THEN 'TEMPERATURE_EXCURSION'
        WHEN metricName = 'rf_power' THEN 'POWER_INSTABILITY'
        ELSE 'PROCESS_DEGRADATION'
    END AS anomalyType,
    CASE
        WHEN ABS((metricValue - baselineValue) / NULLIF(baselineValue, 0)) > 0.40 THEN 'CRITICAL'
        WHEN ABS((metricValue - baselineValue) / NULLIF(baselineValue, 0)) > 0.25 THEN 'HIGH'
        ELSE 'MEDIUM'
    END AS severity,
    DATE_FORMAT(CURRENT_TIMESTAMP, 'yyyy-MM-dd''T''HH:mm:ss''Z''') AS `timestamp`,
    fabId,
    toolId,
    chamberId,
    subsystemId,
    equipmentType,
    metricName,
    metricValue AS currentValue,
    baselineValue,
    CAST(ABS((metricValue - baselineValue) / NULLIF(baselineValue, 0)) * 100 AS DOUBLE) AS deviationPercent,
    CAST(0.0 AS DOUBLE) AS driftRate,
    CAST(ABS((metricValue - baselineValue) / NULLIF(baselineValue, 0)) * 10 AS DOUBLE) AS anomalyScore,
    CAST(
      CASE
        WHEN ABS((metricValue - baselineValue) / NULLIF(baselineValue, 0)) > 0.40 THEN 4
        WHEN ABS((metricValue - baselineValue) / NULLIF(baselineValue, 0)) > 0.25 THEN 12
        ELSE 24
      END AS INT
    ) AS estimatedTimeToFailureHours,
    'Potential throughput loss or unscheduled downtime' AS likelyImpact,
    'Technician review recommended' AS recommendation
FROM `fab.equipment.sensor.events`
WHERE baselineValue IS NOT NULL
  AND ABS((metricValue - baselineValue) / NULLIF(baselineValue, 0)) > 0.15;
```

### 5.4 Understanding the Flink SQL Logic

This statement:
- **Reads** from `fab.equipment.sensor.events`
- **Filters** for events where the metric deviates more than 15% from baseline
- **Classifies** anomaly type based on the metric name
- **Calculates** severity based on deviation magnitude:
  - `CRITICAL`: >40% deviation
  - `HIGH`: >25% deviation
  - `MEDIUM`: >15% deviation
- **Estimates** time to failure based on severity
- **Writes** structured anomaly alerts to `fab.maintenance.anomalies`

> 💡 **Key Insight:** This is a continuous query. Once running, it processes every incoming sensor event in real time and generates anomaly alerts automatically.

### 5.5 Run the Statement

1. Click **Run** in the SQL editor
2. The statement will validate against your schemas
3. If validation succeeds, the statement status will change to **Running**
4. If validation fails, check:
   - Topic names match exactly (case-sensitive)
   - Column names match the registered schemas exactly
   - The `timestamp` field is spelled correctly (not `detectedAt`)

### 5.6 Verify the Statement is Running

1. In the Flink workspace, click **Statements** in the left sidebar
2. You should see your statement with status **Running**
3. Note the statement name (e.g., `statement-12345`)

> ⚠️ **Important:** Leave this statement running. It will continuously process sensor events throughout the rest of the labs.

---

## Step 6: Validation Checklist

Before proceeding to Lab 2, verify you have completed:

- [ ] Confluent Cloud cluster is running
- [ ] Three Kafka topics created:
  - `fab.equipment.sensor.events`
  - `fab.maintenance.anomalies`
  - `fab.maintenance.agent.responses`
- [ ] Three JSON schemas registered in Schema Registry:
  - `fab.equipment.sensor.events-value`
  - `fab.maintenance.anomalies-value`
  - `fab.maintenance.agent.responses-value`
- [ ] Kafka API key and secret saved securely
- [ ] Schema Registry API key and secret saved securely
- [ ] Bootstrap server URL noted
- [ ] Schema Registry URL noted
- [ ] Flink compute pool created and running
- [ ] Flink SQL anomaly detection statement deployed with status **Running**

---

## Troubleshooting

### Flink Statement Fails Validation

**Error:** `Unknown target column 'detectedAt'`

**Cause:** The Flink SQL uses a column name that doesn't exist in the registered schema.

**Solution:** Ensure your Flink SQL uses `timestamp` (not `detectedAt`) to match the schema exactly.

---

**Error:** `Topic 'fab.maintenance.anomalies' not found`

**Cause:** Topic name mismatch or topic not created.

**Solution:** Verify the topic exists and the name in your SQL matches exactly (case-sensitive).

---

### Schema Registration Fails

**Error:** `Invalid JSON Schema`

**Cause:** Syntax error in the pasted schema.

**Solution:** Ensure you copied the entire schema including opening and closing braces. Validate JSON syntax using a tool like jsonlint.com.

---

### Cannot Create API Key

**Error:** `Insufficient permissions`

**Cause:** Your Confluent Cloud account lacks admin privileges.

**Solution:** Contact your Confluent Cloud organization admin to grant you the necessary permissions.

---

## Next Steps

Congratulations! You've set up the Confluent Cloud streaming infrastructure.

**Proceed to [Lab 2: Python Consumer Setup](../lab2-python-consumer-setup/README.md)** to configure the application that bridges Confluent and watsonx Orchestrate.

---

## Additional Resources

- [Confluent Cloud Documentation](https://docs.confluent.io/cloud/current/overview.html)
- [Flink SQL Reference](https://docs.confluent.io/cloud/current/flink/reference/overview.html)
- [Schema Registry Overview](https://docs.confluent.io/platform/current/schema-registry/index.html)
- [JSON Schema Specification](https://json-schema.org/)