# Session Summary: Semiconductor Predictive Maintenance Demo

## Objective

Repurpose the existing Confluent + watsonx Orchestrate + Bob guided labs from:
- financial fraud detection
- retail inventory optimization
- patient vitals monitoring

into a client demo for **predictive maintenance in semiconductor manufacturing equipment**.

The target demo outcome is:
- stream equipment sensor data in real time with Confluent
- detect anomalies with Flink SQL
- alert technicians before unscheduled downtime occurs
- optimize planned downtime scheduling
- provide technicians with immediate, structured maintenance guidance through watsonx Orchestrate

---

## High-Level Architecture Established

The common architecture extracted from the source labs and adapted for the semiconductor use case is:

1. Kafka producer publishes equipment sensor events
2. Confluent/Flink SQL detects anomalies in streaming data
3. Alerts are written to an anomaly topic
4. Python consumer reads anomaly alerts
5. Consumer invokes a watsonx Orchestrate agent
6. Agent returns structured maintenance guidance
7. Consumer validates the response against JSON schema
8. Consumer publishes enriched responses to a final Kafka topic

---

## Repo Analysis Completed

The following source materials were reviewed and used as patterns:

### Fraud detection
- `financial-fraud-detection/README.md`
- `financial-fraud-detection/labs/part1-confluent-cep/lab1-confluent-setup/README.md`
- `financial-fraud-detection/labs/part1-confluent-cep/lab2-testing-fraud-scenarios/README.md`
- `financial-fraud-detection/labs/part2-watsonx-orchestrate/README.md`
- `financial-fraud-detection/labs/part2-watsonx-orchestrate/setup-with-bob.md`

### Retail inventory optimization
- `retail-inventory-optimization/labs/part1-confluent-cep/lab1-confluent-setup/README.md`
- `retail-inventory-optimization/labs/part1-confluent-cep/lab2-testing-inventory-scenarios/README.md`
- `retail-inventory-optimization/labs/part2-watsonx-orchestrate/README.md`

### Patient vitals monitoring
- `patient-vitals-monitoring/README.md`
- `patient-vitals-monitoring/labs/lab3-watsonx-agent-integration/README.md`

### Additional reference
- `/Users/connorwoods/Desktop/WxO Assets/wxO ADK Development Reference.md`

---

## Domain Mapping Completed

The original fraud/inventory concepts were mapped into semiconductor predictive maintenance concepts.

### Example mappings
- fraud alert / velocity alert -> maintenance anomaly alert
- customer / store / patient -> tool / chamber / subsystem
- suspicious transaction / inventory spike -> abnormal sensor behavior
- fraud analyst / inventory planner / clinician -> field technician / remote engineer
- case escalation -> maintenance escalation / work order creation
- stockout risk -> estimated time to failure / downtime risk

---

## New Semiconductor Demo Folder Created

A separate implementation folder was created:

- `semiconductor-predictive-maintenance/`

This folder contains the repurposed implementation for the semiconductor use case.

---

## Files Created for the Semiconductor Demo

### Documentation
- `semiconductor-predictive-maintenance/README.md`

### Consumer app
- `semiconductor-predictive-maintenance/consumer-app/.env.example`
- `semiconductor-predictive-maintenance/consumer-app/requirements.txt`
- `semiconductor-predictive-maintenance/consumer-app/produce_equipment_events.py`
- `semiconductor-predictive-maintenance/consumer-app/consume_maintenance_alerts.py`
- `semiconductor-predictive-maintenance/consumer-app/agent_payload_builder.py`
- `semiconductor-predictive-maintenance/consumer-app/agent_response_producer.py`
- `semiconductor-predictive-maintenance/consumer-app/orchestrate_client.py`
- `semiconductor-predictive-maintenance/consumer-app/response_validator.py`
- `semiconductor-predictive-maintenance/consumer-app/consume_maintenance_alerts_with_agent.py`

### Schemas
- `semiconductor-predictive-maintenance/setup/schemas/equipment-sensor-event.schema.json`
- `semiconductor-predictive-maintenance/setup/schemas/maintenance-anomaly-alert.schema.json`
- `semiconductor-predictive-maintenance/setup/schemas/agent-response.schema.json`

### SQL
- `semiconductor-predictive-maintenance/setup/sql/maintenance_anomaly_detection.sql`

### Test data
- `semiconductor-predictive-maintenance/setup/data/test_equipment_anomalies.csv`

### Knowledge files
- `semiconductor-predictive-maintenance/knowledge/README.md`
- `semiconductor-predictive-maintenance/knowledge/agent-guardrails.txt`
- `semiconductor-predictive-maintenance/knowledge/decision-rules.txt`
- `semiconductor-predictive-maintenance/knowledge/maintenance-playbook.txt`
- `semiconductor-predictive-maintenance/knowledge/tool-baselines.csv`
- `semiconductor-predictive-maintenance/knowledge/service-history-summary.txt`
- `semiconductor-predictive-maintenance/knowledge/troubleshooting-examples.txt`

### ADK / agent artifacts
- `semiconductor-predictive-maintenance/adk/maintenance-alert-knowledge.yaml`
- `semiconductor-predictive-maintenance/adk/semiconductor-maintenance-agent.yaml`
- `semiconductor-predictive-maintenance/adk/exported-agent.yaml`
- `semiconductor-predictive-maintenance/adk/cli-created-agent.yaml`

### Tool experiment artifacts
- `semiconductor-predictive-maintenance/baseline_lookup_tool/baseline_lookup.py`
- `semiconductor-predictive-maintenance/baseline_lookup_tool/requirements.txt`

---

## Kafka Topics Defined

The semiconductor demo uses these topic names:

- `fab.equipment.sensor.events`
- `fab.maintenance.anomalies`
- `fab.maintenance.agent.responses`

---

## Schema / SQL Troubleshooting Resolved

A Flink SQL issue was encountered:

- error: unknown target column `detectedAt`

Root cause:
- the maintenance alert schema used `timestamp`
- the SQL used `detectedAt`

Fix:
- SQL was corrected to use `timestamp`

Result:
- the user confirmed the Flink statement moved to `Running`

---

## Python Environment Troubleshooting Resolved

### Issue 1
`uv sync --locked` failed because the new semiconductor folder did not have a `pyproject.toml`.

Resolution:
- switched to `venv + pip` workflow

### Issue 2
`confluent-kafka` installation failed because the venv had been created with Python 3.14.

Resolution:
- recreated the venv with Python 3.11
- installation succeeded

---

## Lab 2 End-to-End Validation Completed

The semiconductor Part 1 / Lab 2 flow was validated successfully.

Observed result:
- producer sent 12 equipment events
- Flink emitted 6 anomaly alerts
- consumer displayed alerts correctly

This confirmed:
- Kafka producer worked
- Flink SQL anomaly detection worked
## Reconnection / Environment Setup Instructions

Use the following commands when you return to this project and need to reconnect to the local Python environment, the consumer app, and watsonx Orchestrate.

### 1. Open the project root

```bash
cd /Users/connorwoods/Desktop/wxo-confluent-americas
```

### 2. Activate the semiconductor consumer Python virtual environment

If the venv already exists, activate it with:

```bash
cd semiconductor-predictive-maintenance/consumer-app
source .venv/bin/activate
```

If `.venv` does not exist yet, recreate it with Python 3.11 and install dependencies:

```bash
cd /Users/connorwoods/Desktop/wxo-confluent-americas/semiconductor-predictive-maintenance/consumer-app
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Deactivate the Python virtual environment when needed

```bash
deactivate
```

Use this before switching back to ADK / Bob / shell-level tooling if you want a clean shell.

### 4. Consumer app working directory

Most semiconductor demo Python commands should be run from:

```bash
cd /Users/connorwoods/Desktop/wxo-confluent-americas/semiconductor-predictive-maintenance/consumer-app
```

### 5. Run the semiconductor consumer and producer

Start the agent-enabled consumer:

```bash
python consume_maintenance_alerts_with_agent.py
```

Replay the test anomaly data from a second terminal:

```bash
python produce_equipment_events.py --csv-file ../setup/data/test_equipment_anomalies.csv
```

If you only want to inspect raw anomaly alerts without invoking watsonx Orchestrate:

```bash
python consume_maintenance_alerts.py
```

### 6. watsonx Orchestrate runtime environment variables

The consumer expects these values in:

- `semiconductor-predictive-maintenance/consumer-app/.env`

Important WXO fields:

```env
WXO_INSTANCE_URL=https://api.us-south.watson-orchestrate.cloud.ibm.com/instances/07731837-f23f-479a-9bf4-8688092fb499
WXO_AUTH_URL=https://iam.cloud.ibm.com/identity/token
WXO_INSTANCE_CLOUD=ibmcloud
WXO_TIMEOUT_SECONDS=60
WXO_AGENT_ID_OR_NAME=59699420-cf61-4f4b-bdec-bb6bfa53ef13
```

### 7. Direct runtime test against the Bob-created agent

Use this to test the agent outside Kafka before running the full consumer flow.
Replace only `YOUR_REAL_WXO_API_KEY`.

```bash
python - <<'PY'
import requests

INSTANCE_URL = "https://api.us-south.watson-orchestrate.cloud.ibm.com/instances/07731837-f23f-479a-9bf4-8688092fb499"
API_KEY = "YOUR_REAL_WXO_API_KEY"
AGENT_REF = "59699420-cf61-4f4b-bdec-bb6bfa53ef13"

token_resp = requests.post(
    "https://iam.cloud.ibm.com/identity/token",
    headers={"Content-Type": "application/x-www-form-urlencoded"},
    data={
        "grant_type": "urn:ibm:params:oauth:grant-type:apikey",
        "apikey": API_KEY,
    },
    timeout=60,
)
print("TOKEN STATUS:", token_resp.status_code)
token_resp.raise_for_status()
access_token = token_resp.json()["access_token"]

url = f"{INSTANCE_URL}/v1/orchestrate/{AGENT_REF}/chat/completions"
payload = {
    "messages": [
        {
            "role": "user",
            "content": "{\"alertId\":\"TEST-BOB-UUID\",\"toolId\":\"ETCH-01\",\"chamberId\":\"CH-01\",\"subsystemId\":\"vacuum_pump\",\"anomalyType\":\"VIBRATION_SPIKE\",\"severity\":\"HIGH\",\"timestamp\":\"2026-05-28T17:00:00Z\",\"metricName\":\"pump_vibration\",\"currentValue\":6.1,\"baselineValue\":4.2,\"deviationPercent\":45.2,\"anomalyScore\":0.91,\"estimatedTimeToFailureHours\":8}"
        }
    ]
}

resp = requests.post(
    url,
    headers={
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
    },
    json=payload,
    timeout=120,
)
print("URL:", url)
print("AGENT STATUS:", resp.status_code)
print(resp.text)
PY
```

### 8. ADK / Orchestrate CLI notes

During this session, the `orchestrate` CLI was not consistently available in every shell. Bob WXO Agent Architect mode became the reliable control plane for:
- listing agents
- listing knowledge bases
- removing agents / KBs
- creating knowledge bases
- creating agents
- retrieving runtime identifiers

If you want to retry the ADK CLI later, first verify whether it is available:

```bash
which orchestrate
command -v orchestrate
```

If those return nothing, use Bob instead of assuming the CLI is available.

### 9. Bob MCP configuration used in this workspace

The project-level Bob MCP config is:

- `.bob/mcp.json`

It was updated so Bob uses the absolute `uvx` path:

```json
{
  "mcpServers": {
    "watsonx-orchestrate-adk": {
      "command": "/Users/connorwoods/.local/bin/uvx",
      "args": ["ibm-watsonx-orchestrate-mcp-server"]
    }
  }
}
```

This fixed the earlier Bob error:

- `spawn uvx ENOENT`

### 10. Recommended terminal layout

When running the demo:

- Terminal 1:
  ```bash
  cd /Users/connorwoods/Desktop/wxo-confluent-americas/semiconductor-predictive-maintenance/consumer-app
  source .venv/bin/activate
  python consume_maintenance_alerts_with_agent.py
  ```

- Terminal 2:
  ```bash
  cd /Users/connorwoods/Desktop/wxo-confluent-americas/semiconductor-predictive-maintenance/consumer-app
  source .venv/bin/activate
  python produce_equipment_events.py --csv-file ../setup/data/test_equipment_anomalies.csv
  ```

- Terminal 3:
  use for one-off direct runtime tests, Bob/ADK troubleshooting, or environment inspection

### 11. Current Bob-created WXO objects

Knowledge base:
- `maintenance_alert_knowledge`
- ID: `d3b64d87-470c-4976-89dd-16e617686604`

Agent:
- Name: `Semiconductor_Maintenance_Alert_Processor`
- ID: `59699420-cf61-4f4b-bdec-bb6bfa53ef13`

For the next runtime validation step, prefer the UUID in `WXO_AGENT_ID_OR_NAME`.
- anomaly topic wiring worked
- consumer logic worked

---

## Bob / MCP / ADK Troubleshooting Completed

### Bob MCP issue
Bob initially failed with:
- `spawn uvx ENOENT`

Root cause:
- Bob could not find `uvx` on PATH

Fix:
- `.bob/mcp.json` was updated to use the absolute path to `uvx`

Current `.bob/mcp.json`:
- uses `/Users/connorwoods/.local/bin/uvx` for the ADK MCP server

This allowed Bob to access the watsonx Orchestrate ADK MCP server.

---

## Earlier Part 2 Troubleshooting History

Before the Bob-first rebuild, several Part 2 approaches were attempted:

1. ADK YAML import path
2. CLI-created native agent path
3. direct runtime invocation tests
4. `.env` switching between agent name and UUID
5. consumer replay tests

### Earlier runtime behaviors observed
- using one earlier agent name produced HTTP 500
- using one earlier UUID produced HTTP 404
- later, using the current live UUID produced HTTP 200 but returned an internal agent error message

### Important diagnostic improvement
The later direct runtime test showed:
- auth succeeded
- runtime URL was valid
- agent UUID was valid
- the failure was inside the agent configuration

Returned error content indicated:
- invalid provider configuration
- `path: targets,0,provider`
- invalid provider value

Interpretation:
- the request was reaching a real agent
- the agent’s internal WXO model/provider configuration was invalid
- this justified a clean rebuild rather than more `.env` changes

---

## Clean Part 2 Reset Performed

Using Bob WXO Agent Architect mode, the live WXO environment was reset.

Post-reset state:
- only `AskOrchestrate` remained
- no maintenance knowledge base remained

This confirmed the reset was clean.

---

## Bob-First Rebuild Performed

### Knowledge base created successfully
Knowledge base:
- `maintenance_alert_knowledge`

Knowledge base ID:
- `d3b64d87-470c-4976-89dd-16e617686604`

Uploaded files:
- `agent-guardrails.txt`
- `decision-rules.txt`
- `maintenance-playbook.txt`
- `tool-baselines.csv`
- `service-history-summary.txt`
- `troubleshooting-examples.txt`

### Agent created successfully
Agent name:
- `Semiconductor_Maintenance_Alert_Processor`

Display name:
- `Semiconductor Maintenance Alert Processor`

Model:
- `ibm/granite-3-8b-instruct`

Knowledge base attached:
- `maintenance_alert_knowledge`

### Runtime identifiers returned by Bob
Agent name:
- `Semiconductor_Maintenance_Alert_Processor`

Agent UUID:
- `59699420-cf61-4f4b-bdec-bb6bfa53ef13`

Bob indicated either could be used in the runtime path, but the recommended next test was to use the UUID first to avoid name-resolution ambiguity.

---

## Current Recommended Runtime Configuration

The next recommended `.env` value for the semiconductor consumer is:

```env
WXO_AGENT_ID_OR_NAME=59699420-cf61-4f4b-bdec-bb6bfa53ef13
```

Other expected WXO-related environment variables remain:

```env
WXO_INSTANCE_URL=https://api.us-south.watson-orchestrate.cloud.ibm.com/instances/07731837-f23f-479a-9bf4-8688092fb499
WXO_AUTH_URL=https://iam.cloud.ibm.com/identity/token
WXO_INSTANCE_CLOUD=ibmcloud
WXO_TIMEOUT_SECONDS=60
```

---

## Current Technical Status

### Completed
- repo analysis
- architecture extraction
- domain mapping
- semiconductor implementation folder creation
- schemas, SQL, test data, and consumer app creation
- Flink SQL fix
- Lab 2 validation
- Bob MCP fix
- Part 2 reset
- Bob-created knowledge base
- Bob-created native agent
- runtime identifier retrieval

### Not yet completed
- direct runtime validation of the newly Bob-created agent
- `.env` update to the new UUID
- end-to-end validation of `consume_maintenance_alerts_with_agent.py`
- publishing successful messages to `fab.maintenance.agent.responses`

---

## Immediate Next Step

The next step that was in progress at the end of this session was:

1. update:
   - `semiconductor-predictive-maintenance/consumer-app/.env`

   set:
   ```env
   WXO_AGENT_ID_OR_NAME=59699420-cf61-4f4b-bdec-bb6bfa53ef13
   ```

2. run a direct runtime test outside Kafka against:
   - `/v1/orchestrate/59699420-cf61-4f4b-bdec-bb6bfa53ef13/chat/completions`

3. if successful:
   - run `python consume_maintenance_alerts_with_agent.py`
   - replay `python produce_equipment_events.py --csv-file ../setup/data/test_equipment_anomalies.csv`
   - validate output on `fab.maintenance.agent.responses`

---

## Important Notes

### CLI inconsistency
At one point, `orchestrate` worked in a prior shell/session, but later was not available in the current shell. Because of that, Bob WXO Agent Architect mode became the primary control plane for reset and rebuild.

### Security note
A real WXO API key was exposed during troubleshooting in terminal output / chat context. That key should be rotated if it has not already been rotated.

---

## Suggested Follow-Up Actions

1. Run the direct runtime UUID test against the newly Bob-created agent
2. If the direct test returns valid JSON:
   - update `.env`
   - rerun the consumer
   - replay anomaly data
3. If the direct test still fails:
   - capture exact response body
   - compare behavior for UUID vs name
   - prepare a focused WXO support escalation with:
     - new agent UUID
     - knowledge base ID
     - exact runtime response
     - confirmation that the agent was created through Bob WXO Agent Architect mode

---

## Session Outcome Summary

This session successfully transformed the original fraud/inventory demo patterns into a semiconductor predictive maintenance implementation, validated the Confluent/Flink portion end-to-end, diagnosed multiple WXO runtime issues, and completed a clean Bob-first rebuild of Part 2 with a new knowledge base and native agent. The remaining work is limited to validating the newly rebuilt agent runtime and completing the final end-to-end agent response flow.