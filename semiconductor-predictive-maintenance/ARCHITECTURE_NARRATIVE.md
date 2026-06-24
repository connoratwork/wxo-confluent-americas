# Architecture Narrative: Semiconductor Predictive Maintenance Demo

## Executive Summary

This demo shows how Confluent, watsonx Orchestrate, and Bob can be combined to create a predictive maintenance workflow for semiconductor manufacturing equipment.

The architecture continuously ingests equipment telemetry, detects anomalies in motion, enriches those anomalies with AI-driven maintenance reasoning, and delivers technician-ready guidance before an equipment issue becomes unscheduled downtime.

The design is intentionally simple enough for a live demo, but realistic enough to map to a production architecture.

The current implementation now includes the full technician experience layer:
- phone-style proactive alerting
- automatic CMMS-style issue creation
- technician Q&A backed by a second watsonx Orchestrate agent
- optional handoff into the native watsonx Orchestrate experience

---

## 1. Business Objective

Semiconductor manufacturers depend on highly available, tightly controlled equipment. Small degradations in vibration, pressure, RF power, or thermal behavior can quickly become:

- tool downtime
- wafer quality issues
- throughput loss
- missed production targets
- expensive emergency service events

The objective of this architecture is to move from reactive maintenance to predictive maintenance by:

- detecting abnormal operating conditions early
- prioritizing issues by urgency and likely impact
- recommending the right maintenance action
- helping technicians decide whether to intervene immediately or align with planned downtime
- giving technicians immediate access to troubleshooting guidance

---

## 2. High-Level Architecture

At a high level, the architecture has six layers:

1. **Telemetry generation**
2. **Streaming ingestion and anomaly detection**
3. **AI enrichment and maintenance reasoning**
4. **Technician alert and issue creation**
5. **Technician portal experience**
6. **Technician follow-up interaction**

---

## 3. Layer 1: Telemetry Generation

The first layer represents semiconductor equipment and subsystem telemetry.

Examples include:
- vacuum pump vibration
- chamber pressure
- chamber temperature
- RF generator power
- cycle time or process duration

In the demo, these events are generated from a CSV-backed producer script. In a real deployment, they would come from:
- equipment controllers
- edge gateways
- MES-integrated telemetry feeds
- historian or OT streaming connectors
- industrial protocols bridged into Kafka

Each event includes identifiers such as:
- tool ID
- chamber ID
- subsystem ID
- metric name
- current value
- baseline value
- timestamp

This creates the raw operational signal needed for predictive maintenance.

---

## 4. Layer 2: Streaming Ingestion and Anomaly Detection with Confluent

The second layer is Confluent Cloud.

### Input topic

Raw sensor events are written to:

- `fab.equipment.sensor.events`

This topic represents the live telemetry stream.

### Schema governance

JSON Schemas are registered in Schema Registry so that:
- producers publish consistent event structures
- downstream consumers can deserialize safely
- the demo reflects governed event contracts

### Stream processing with Flink SQL

Confluent Flink SQL continuously evaluates the incoming stream and identifies abnormal conditions.

Examples of anomaly patterns:
- vibration spike
- pressure drift
- temperature excursion
- RF power instability
- process degradation
- multi-signal degradation

The Flink statement transforms raw telemetry into maintenance anomaly alerts and publishes them to:

- `fab.maintenance.anomalies`

This is the first major value point in the architecture:

**the system detects a problem before a failure occurs.**

---

## 5. Layer 3: AI Enrichment and Maintenance Reasoning with watsonx Orchestrate

The third layer is the AI reasoning layer.

A Python consumer subscribes to:

- `fab.maintenance.anomalies`

For each anomaly alert, it:
1. reads the alert
2. builds a structured agent request
3. invokes a watsonx Orchestrate maintenance alert agent synchronously
4. validates the returned JSON
5. publishes the enriched result to:

- `fab.maintenance.agent.responses`

### Role of the maintenance alert agent

The maintenance alert agent converts anomaly data into technician-ready maintenance guidance.

Instead of returning only:
- anomaly type
- deviation
- severity

it returns:
- urgency level
- urgency score
- likely cause
- recommended actions
- downtime recommendation
- escalation requirement
- technician summary
- explanation grounded in uploaded knowledge

### Knowledge grounding

The maintenance alert agent uses a maintenance knowledge base containing:
- decision rules
- maintenance playbook
- troubleshooting examples
- service history summary
- tool baselines
- guardrails

This allows the agent to produce responses that are:
- operationally relevant
- consistent
- explainable
- aligned to semiconductor maintenance scenarios

This is the second major value point:

**the system does not just detect anomalies; it explains what technicians should do next.**

---

## 6. Layer 4: Technician Alert and Issue Creation

The fourth layer is the event-to-experience bridge.

A notification consumer subscribes to:

- `fab.maintenance.agent.responses`

For each enriched response, it:
1. reads the technician-ready maintenance guidance
2. creates a simulated SMS-style notification
3. creates or updates a CMMS-style issue record
4. stores the result for the portal experience

This layer is implemented as a lightweight presentation and record-creation service rather than a full enterprise CMMS integration.

### Why this layer matters

This is where the architecture becomes operationally visible.

Instead of stopping at a Kafka topic or terminal log, the system now creates:
- a proactive technician notification
- a persistent issue record
- a navigable workflow from alert to action

This is the third major value point:

**the technician is proactively alerted and an issue record is created before the issue becomes an outage.**

---

## 7. Layer 5: Technician Portal Experience

The fifth layer is the technician-facing portal.

The current demo portal provides:
- a Work Queue
- an SMS Inbox
- a standalone phone-only notification view
- issue detail pages
- a technician execution plan
- a technician Q&A panel
- optional handoff into watsonx Orchestrate

### Phone-first experience

The standalone phone view simulates a technician receiving anomaly notifications in real time.

This is useful in the demo because it makes the proactive alert visible before showing the full portal.

### CMMS-style issue record

When the technician clicks a notification, the full issue record opens in the portal.

The issue record presents:
- record ID
- tool and subsystem context
- anomaly type
- urgency
- likely cause
- technician execution plan
- technician summary

This creates a realistic operational story:
1. anomaly detected
2. technician alerted
3. issue record created
4. technician begins guided response

---

## 8. Layer 6: Technician Follow-Up Interaction

The sixth layer is conversational support for the technician.

After receiving an alert, technicians often need follow-up guidance such as:
- What should I inspect first?
- What parts are most likely failing?
- What is the risk to wafer quality?
- What should I tell remote engineering?
- What evidence supports the likely cause?

The current implementation includes a second watsonx Orchestrate agent:

- `Semiconductor_Technician_Copilot`

This agent:
- accepts natural language questions
- reuses the maintenance knowledge base
- receives issue context from the portal
- answers in technician-friendly language
- is separate from the Kafka-triggered maintenance alert agent

### Why the second agent matters

The first agent is optimized for structured triage.
The second agent is optimized for interactive troubleshooting.

This separation keeps the architecture clean:
- Agent 1 handles event-driven alert reasoning
- Agent 2 handles technician conversation

This is the fourth major value point:

**the technician can move directly from alert to guided troubleshooting without searching across manuals and service notes.**

---

## 9. End-to-End Data Flow

The end-to-end flow is:

1. Equipment telemetry is generated
2. Events are published to `fab.equipment.sensor.events`
3. Flink SQL detects abnormal patterns
4. Anomaly alerts are published to `fab.maintenance.anomalies`
5. Python consumer reads anomaly alerts
6. Consumer invokes the watsonx Orchestrate maintenance alert agent
7. Agent uses the maintenance knowledge base to generate maintenance guidance
8. Enriched response is validated locally
9. Enriched response is published to `fab.maintenance.agent.responses`
10. Notification service consumes the enriched response
11. SMS-style notification and issue record are created
12. Technician opens the issue in the portal
13. Technician asks follow-up questions to the technician copilot agent
14. Technician can optionally continue in watsonx Orchestrate

---

## 10. Why Confluent Matters in This Architecture

Confluent provides the real-time event backbone.

Its role is to:
- ingest telemetry continuously
- decouple producers and consumers
- support governed event contracts
- enable stream processing with Flink
- make anomaly alerts available to multiple downstream consumers

Without Confluent, the architecture would be point-to-point and much harder to scale.

Confluent is what makes the system event-driven and real-time.

---

## 11. Why watsonx Orchestrate Matters in This Architecture

watsonx Orchestrate provides the reasoning layer.

Its role is to:
- interpret anomaly context
- apply maintenance knowledge
- generate technician-ready recommendations
- support explainability
- enable conversational technician workflows

Without watsonx Orchestrate, the system would stop at anomaly detection.

watsonx Orchestrate is what turns detection into action.

---

## 12. Why Bob Matters in This Architecture

Bob is the operational interface used to create and manage the watsonx Orchestrate assets.

Its role in this demo is to:
- create the knowledge base
- upload maintenance documents
- create the native agents
- attach the knowledge base
- verify runtime identifiers
- support the rebuild workflow

Bob simplifies the setup and management of the AI layer.

---

## 13. Production Mapping

Although this is a demo, the architecture maps cleanly to production patterns.

### Demo implementation
- CSV-backed producer
- Python consumers
- SQLite-backed portal storage
- simulated SMS notifications
- CMMS-style local portal
- manually curated knowledge files

### Production equivalent
- live OT or equipment telemetry
- managed Kafka producers and consumers
- enterprise notification channels
- CMMS / FSM integration
- service ticket automation
- richer maintenance knowledge sources
- role-based technician copilots
- mobile technician applications

The demo is therefore credible as both:
- a proof of concept
- a blueprint for expansion

---

## 14. Key Business Outcomes

This architecture supports several business outcomes:

### Reduced unscheduled downtime
By detecting degradation early and recommending intervention before failure.

### Better maintenance scheduling
By distinguishing between immediate intervention and planned downtime.

### Faster technician response
By translating telemetry into clear operational guidance and delivering it immediately.

### Better knowledge access
By grounding recommendations and follow-up answers in maintenance playbooks, rules, and service history.

### Improved operational consistency
By giving technicians a repeatable, explainable decision-support workflow.

### Better demo credibility
By showing not just detection and AI reasoning, but the actual technician experience from alert to issue to Q&A.

---

## 15. Recommended Diagram Structure

If you are drawing or presenting the architecture, use these boxes from left to right:

1. **Semiconductor Equipment Telemetry**
2. **Confluent Cloud / Kafka Topics**
3. **Flink SQL Anomaly Detection**
4. **watsonx Orchestrate Maintenance Alert Agent**
5. **Agent Response Topic**
6. **Notification / Record Service**
7. **Phone Alert + CMMS Portal**
8. **watsonx Orchestrate Technician Copilot**

Supporting artifacts:
- Schema Registry above the Kafka topics
- Maintenance knowledge base connected to both WXO agents

---

## 16. Suggested Architecture Diagram Narrative

When presenting the diagram, use this talk track:

"On the left, semiconductor equipment emits telemetry such as vibration, pressure, RF power, and cycle time. That telemetry streams into Confluent Cloud, where Flink continuously evaluates the data for abnormal patterns. When an anomaly is detected, an alert is published to a maintenance anomaly topic. A Python consumer then invokes a watsonx Orchestrate maintenance alert agent, which uses maintenance knowledge to determine urgency, likely cause, recommended actions, and the right downtime strategy. The enriched result is published to a technician-facing response topic. A notification and record service consumes that response and creates both a phone-style alert and a CMMS-style issue record. The technician opens the issue in the portal and can immediately ask follow-up questions through a second watsonx Orchestrate technician copilot agent grounded in the same maintenance knowledge."

---

## 17. Final Positioning Statement

This architecture demonstrates how event streaming and AI orchestration can work together to create a predictive maintenance workflow for semiconductor operations.

Confluent detects what is changing.
watsonx Orchestrate explains what it means.
The technician gets actionable guidance before downtime occurs.
