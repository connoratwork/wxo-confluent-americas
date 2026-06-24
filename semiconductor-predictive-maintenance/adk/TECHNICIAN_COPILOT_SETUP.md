# Technician Copilot Agent Setup

This guide adds a **second** watsonx Orchestrate agent for technician follow-up Q&A without changing the existing Kafka-triggered maintenance alert workflow.

## Safety / isolation

This setup does **not** replace or modify:

- `Semiconductor_Maintenance_Alert_Processor`
- `fab.equipment.sensor.events`
- `fab.maintenance.anomalies`
- `fab.maintenance.agent.responses`
- the existing Confluent → Flink → WXO → Kafka pipeline

It adds a separate interactive agent:

- `Semiconductor_Technician_Copilot`

This second agent is intended to be called only from the demo portal issue-detail page.

---

## Files

- Agent definition:
  - `adk/technician-copilot-agent.yaml`
- Existing shared knowledge base:
  - `adk/maintenance-alert-knowledge.yaml`

The technician copilot reuses the existing `maintenance_alert_knowledge` knowledge base.

---

## Recommended deployment path

Use ADK/CLI for reproducibility first, then verify/manage in Bob.

---

## 1. Open terminal in project folder

```bash
cd /Users/connorwoods/Desktop/wxo-confluent-americas/semiconductor-predictive-maintenance
```

---

## 2. Confirm ADK environment is active

List environments:

```bash
orchestrate env list
```

If needed, activate your existing environment:

```bash
orchestrate env activate confluent_bootcamp --api-key <WXO_API_KEY>
```

Use the same environment already used for the working maintenance alert agent.

---

## 3. Ensure the shared knowledge base exists

Because this agent reuses the existing knowledge base, first verify or import:

```bash
orchestrate knowledge-bases import -f adk/maintenance-alert-knowledge.yaml
```

If it already exists, that is fine.

---

## 4. Import the technician copilot agent

```bash
orchestrate agents import -f adk/technician-copilot-agent.yaml
```

---

## 5. Deploy the technician copilot agent

```bash
orchestrate agents deploy Semiconductor_Technician_Copilot
```

---

## 6. Verify the agent exists

```bash
orchestrate agents list
```

You should see both:

- `Semiconductor_Maintenance_Alert_Processor`
- `Semiconductor_Technician_Copilot`

---

## 7. Optional: verify in Bob / watsonx Orchestrate UI

Open Bob or the WXO UI and confirm the new agent appears.

Important:
- do not edit the existing maintenance alert agent unless you intentionally want to change the Kafka pipeline behavior
- this technician copilot is separate by design

---

## 8. Expected input shape for the technician copilot

The web app should send a payload shaped like:

```json
{
  "issueContext": {
    "recordId": "PM-10004",
    "sourceAlertId": "alert-004",
    "toolId": "ETCH-TOOL-07",
    "chamberId": "C2",
    "subsystemId": "VACUUM_PUMP",
    "anomalyType": "VIBRATION_SPIKE",
    "severity": "CRITICAL",
    "urgencyLevel": "CRITICAL",
    "urgencyScore": 9,
    "likelyCause": "Mechanical degradation of vacuum pump bearings or mounting imbalance",
    "failureMode": "Bearing wear or pump imbalance",
    "operationalRisk": "Potential throughput loss or unscheduled downtime",
    "downtimeRecommendation": "IMMEDIATE_INTERVENTION",
    "escalationRequired": true,
    "recommendedActions": [
      "INSPECT_IMMEDIATELY",
      "REDUCE_LOAD",
      "ESCALATE_TO_REMOTE_ENGINEERING",
      "CREATE_WORK_ORDER"
    ],
    "technicianSummary": "Vacuum pump vibration is 53% above baseline, trending degrading...",
    "explanation": "Detailed explanation text"
  },
  "technicianQuestion": "What should I inspect first?"
}
```

The agent returns plain text.

---

## 9. Important design note

This is intentionally a second-stage agent.

Architecture remains:

1. Confluent streams telemetry
2. Flink detects anomalies
3. `Semiconductor_Maintenance_Alert_Processor` enriches anomaly alerts
4. portal creates issue record
5. `Semiconductor_Technician_Copilot` answers technician follow-up questions

This separation improves demo safety and keeps the existing working pipeline stable.

---

## 10. Next implementation step

After deployment, wire the demo portal chat panel to call this new agent instead of the local fallback assistant.

That wiring should:
- read the issue record from SQLite
- build `issueContext`
- send `issueContext + technicianQuestion` to the new WXO agent
- render the returned plain-text answer in the issue chat history

# Made with Bob