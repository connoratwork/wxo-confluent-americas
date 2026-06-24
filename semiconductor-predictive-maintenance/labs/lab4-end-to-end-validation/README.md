# Lab 4: End-to-End Validation

## Objective

Validate the complete pipeline from sensor events through AI-enriched responses by integrating the Python consumer with the watsonx Orchestrate agent.

**Duration:** 20-30 minutes

## Prerequisites

- Completed Labs 1, 2, and 3
- Agent UUID from Lab 3
- Flink SQL statement still running
- Python virtual environment from Lab 2

## Architecture Context

```
Sensor Events → Flink SQL → Anomalies → Python Consumer → WXO Agent → Enriched Responses
```

---

## Step 1: Update Environment Configuration

### 1.1 Edit .env File

Navigate to `semiconductor-predictive-maintenance/consumer-app/` and edit `.env`:

```bash
# Add these watsonx Orchestrate values:
WXO_INSTANCE_URL=https://your-wxo-instance-url
WXO_API_KEY=your-wxo-api-key
WXO_INSTANCE_CLOUD=ibmcloud
WXO_AGENT_ID_OR_NAME=your-agent-uuid-from-lab3
WXO_TIMEOUT_SECONDS=30
```

Replace placeholders with your actual values from Lab 3.

---

## Step 2: Run the Full Consumer with Agent Integration

### 2.1 Activate Virtual Environment

```bash
cd semiconductor-predictive-maintenance/consumer-app
source venv/bin/activate
```

### 2.2 Start the Agent-Integrated Consumer

```bash
python consume_maintenance_alerts_with_agent.py
```

**Expected output:**
```
Starting maintenance anomaly alert consumer with watsonx Orchestrate agent...
Subscribed to topic: fab.maintenance.anomalies
Agent ID: your-agent-uuid
Waiting for messages...
```

---

## Step 3: Replay Test Events

### 3.1 Open a Second Terminal

Keep the consumer running in Terminal 1.

### 3.2 Produce Test Events

In Terminal 2:

```bash
cd semiconductor-predictive-maintenance/consumer-app
source venv/bin/activate
python produce_equipment_events.py --csv-file ../setup/data/test_equipment_anomalies.csv
```

### 3.3 Watch the Consumer Terminal

You should see:

```
[2024-06-24 17:00:00] Received anomaly alert: ALERT-...
[2024-06-24 17:00:01] Calling watsonx Orchestrate agent...
[2024-06-24 17:00:03] Agent response received
[2024-06-24 17:00:03] Response validation: PASSED
[2024-06-24 17:00:03] Published enriched response to fab.maintenance.agent.responses
```

---

## Step 4: Verify Agent Responses in Confluent Cloud

### 4.1 Check the Agent Responses Topic

1. Open Confluent Cloud console
2. Navigate to **Topics** → `fab.maintenance.agent.responses`
3. Click **Messages**
4. You should see enriched responses with:
   - `maintenanceAnalysis`
   - `agentDecision`
   - `technicianSummary`
   - `explanation`

**Sample enriched response:**
```json
{
  "alertId": "ALERT-1719252123-TOOL-FAB1-ETCH-001",
  "toolId": "TOOL-FAB1-ETCH-001",
  "chamberId": "CHAMBER-A",
  "subsystemId": "VACUUM-PUMP-01",
  "anomalyType": "VIBRATION_SPIKE",
  "severity": "HIGH",
  "maintenanceAnalysis": {
    "baselineValue": 5.0,
    "currentValue": 8.5,
    "deviationPercent": 70.0,
    "anomalyScore": 7.0,
    "anomalyTrend": "Increasing",
    "likelyFailureMode": "Bearing wear or imbalance",
    "operationalRisk": "High risk of pump failure"
  },
  "agentDecision": {
    "urgencyLevel": "HIGH",
    "urgencyScore": 8,
    "recommendedActions": [
      "Inspect vacuum pump bearings",
      "Check for debris or contamination",
      "Verify pump alignment"
    ],
    "downtimeRecommendation": "NEXT_PLANNED_DOWNTIME",
    "likelyCause": "Bearing degradation",
    "escalationRequired": false
  },
  "technicianSummary": "Vacuum pump vibration 70% above baseline. Inspect bearings during next planned downtime.",
  "explanation": "The vibration spike indicates likely bearing wear. Address during next maintenance window to prevent unscheduled downtime."
}
```

---

## Step 5: Validation Checklist

- [ ] Consumer successfully connects to Kafka
- [ ] Consumer calls watsonx Orchestrate agent for each anomaly
- [ ] Agent returns valid JSON responses
- [ ] Response validation passes
- [ ] Enriched responses published to `fab.maintenance.agent.responses`
- [ ] Messages visible in Confluent Cloud console

---

## Troubleshooting

### Consumer Cannot Connect to watsonx Orchestrate

**Error:** `Failed to call agent: 401 Unauthorized`

**Solution:**
- Verify `WXO_API_KEY` in `.env` is correct
- Ensure API key has not expired
- Rotate key if necessary

---

### Agent Returns Non-JSON Response

**Error:** `Response validation: FAILED - Expected JSON`

**Solution:**
- Agent may not be following JSON instructions
- Update agent instructions in Bob to be more explicit
- Try a different model

---

### Schema Validation Fails

**Error:** `Response validation: FAILED - Missing required field`

**Solution:**
- Agent response doesn't match expected schema
- Update agent instructions to include all required fields
- Provide the exact JSON schema in the agent prompt

---

## Next Steps

Excellent! The core pipeline is working end-to-end.

**Proceed to [Lab 5: CMMS Web Application](../lab5-cmms-web-app/README.md)** to deploy the technician-facing demo interface.

---

## Additional Resources

- [Python Kafka Consumer Best Practices](https://docs.confluent.io/kafka-clients/python/current/overview.html#python-best-practices)
- [watsonx Orchestrate Runtime API](https://cloud.ibm.com/apidocs/watsonx-orchestrate)
- [JSON Schema Validation in Python](https://python-jsonschema.readthedocs.io/)
