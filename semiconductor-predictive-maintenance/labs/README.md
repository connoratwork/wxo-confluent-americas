# Semiconductor Predictive Maintenance Demo - Lab Series

This lab series teaches you how to build an end-to-end semiconductor predictive maintenance demo using Confluent Cloud, watsonx Orchestrate, and a custom CMMS web application.

## Business Value

Semiconductor manufacturing equipment represents a critical investment for chip fabrication facilities. Unplanned downtime can cost hundreds of thousands of dollars per hour in lost production. This demo showcases how real-time streaming data, AI-powered anomaly detection, and intelligent maintenance guidance can:

- **Reduce unplanned downtime** by detecting equipment anomalies before they cause failures
- **Optimize maintenance scheduling** by providing data-driven recommendations on intervention timing
- **Empower field technicians** with instant access to AI-generated maintenance guidance and historical context
- **Improve equipment utilization** by shifting from reactive to predictive maintenance strategies

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────────────┐
│                    Semiconductor Fab Equipment                       │
│                  (Etch, Deposition, Lithography Tools)              │
└────────────────────────────┬────────────────────────────────────────┘
                             │ Sensor Events
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                         Confluent Cloud                              │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │  Topic: fab.equipment.sensor.events                          │  │
│  │  (Temperature, Vibration, Pressure, Power, Throughput)       │  │
│  └────────────────────────┬─────────────────────────────────────┘  │
│                           │                                          │
│                           ▼                                          │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │  Flink SQL Anomaly Detection                                 │  │
│  │  - Event-time processing with watermarks                     │  │
│  │  - Deviation from baseline detection                         │  │
│  │  - Severity classification                                   │  │
│  └────────────────────────┬─────────────────────────────────────┘  │
│                           │                                          │
│                           ▼                                          │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │  Topic: fab.maintenance.anomalies                            │  │
│  │  (Anomaly alerts with context and severity)                  │  │
│  └────────────────────────┬─────────────────────────────────────┘  │
└───────────────────────────┼──────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    Python Consumer Application                       │
│  - Consumes anomaly alerts from Kafka                               │
│  - Builds structured payload for watsonx Orchestrate agent          │
│  - Validates agent response against JSON schema                     │
│  - Publishes enriched response back to Kafka                        │
└────────────────────────────┬────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      watsonx Orchestrate                             │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │  Knowledge Base: maintenance_alert_knowledge                 │  │
│  │  - Maintenance playbooks                                     │  │
│  │  - Decision rules                                            │  │
│  │  - Tool baselines and service history                        │  │
│  │  - Troubleshooting examples                                  │  │
│  └──────────────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │  Agent: Semiconductor_Maintenance_Alert_Processor            │  │
│  │  - Analyzes anomaly context                                  │  │
│  │  - Determines urgency and recommended actions                │  │
│  │  - Returns structured JSON response                          │  │
│  └──────────────────────────────────────────────────────────────┘  │
└────────────────────────────┬────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                         Confluent Cloud                              │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │  Topic: fab.maintenance.agent.responses                      │  │
│  │  (AI-enriched maintenance recommendations)                   │  │
│  └────────────────────────┬─────────────────────────────────────┘  │
└───────────────────────────┼──────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      CMMS Web Application                            │
│  - Notification service creates issue records                       │
│  - Simulated SMS alerts to technicians                              │
│  - Work queue dashboard                                             │
│  - Issue detail pages with AI-generated guidance                    │
│  - Technician Q&A copilot (second watsonx Orchestrate agent)        │
└─────────────────────────────────────────────────────────────────────┘
```

## Prerequisites

Before starting these labs, ensure you have:

- **Confluent Cloud account** with admin access
- **IBM Cloud account** with watsonx Orchestrate instance provisioned
- **Python 3.11** installed (required for confluent-kafka compatibility)
- **Bob (watsonx Orchestrate Agent Architect)** access
- **watsonx Orchestrate ADK CLI** installed
- **Git** for cloning this repository
- **Terminal/command line** familiarity
- **Basic understanding** of Kafka concepts (topics, producers, consumers)

## Lab Structure

This demo is organized into five progressive labs:

### [Lab 1: Confluent Cloud Setup](lab1-confluent-setup/README.md)
**Duration:** 30-45 minutes

Set up your Confluent Cloud environment, create Kafka topics, register JSON schemas, and deploy the Flink SQL anomaly detection statement.

**What you'll learn:**
- Creating a Confluent Cloud cluster
- Configuring Kafka topics with appropriate retention and partitions
- Using Schema Registry for data contracts
- Writing and deploying Flink SQL for real-time stream processing
- Understanding event-time processing and watermarks

### [Lab 2: Python Consumer Setup](lab2-python-consumer-setup/README.md)
**Duration:** 20-30 minutes

Configure the Python consumer application that bridges Confluent and watsonx Orchestrate.

**What you'll learn:**
- Why Python 3.11 is required
- Creating and managing Python virtual environments
- Configuring Kafka connection parameters
- Running producers and consumers
- Validating message flow through Kafka topics

### [Lab 3: watsonx Orchestrate Agent](lab3-watsonx-orchestrate-agent/README.md)
**Duration:** 45-60 minutes

Create the watsonx Orchestrate knowledge base and native agent that provides AI-powered maintenance guidance.

**What you'll learn:**
- Connecting Bob to the watsonx Orchestrate ADK
- Creating and populating a knowledge base
- Building a native agent with structured output
- Retrieving agent runtime identifiers
- Testing agent invocation directly
- Troubleshooting common agent deployment issues

### [Lab 4: End-to-End Validation](lab4-end-to-end-validation/README.md)
**Duration:** 20-30 minutes

Validate the complete pipeline from sensor events through AI-enriched responses.

**What you'll learn:**
- Wiring the Python consumer to the watsonx Orchestrate agent
- Replaying test anomaly scenarios
- Monitoring message flow across all three topics
- Interpreting agent responses
- Debugging common integration failures

### [Lab 5: CMMS Web Application](lab5-cmms-web-app/README.md)
**Duration:** 30-45 minutes

Deploy and demonstrate the technician-facing CMMS web application.

**What you'll learn:**
- How the notification service creates issue records
- Running the Flask web application locally
- Demonstrating the iPhone-style SMS alert experience
- Presenting the work queue and issue detail pages
- Using the technician Q&A copilot
- Narrating the demo for client presentations

## Getting Started

1. **Clone this repository:**
   ```bash
   git clone <repository-url>
   cd semiconductor-predictive-maintenance
   ```

2. **Start with Lab 1** and proceed sequentially through each lab.

3. **Keep your credentials secure.** Never commit API keys or passwords to version control.

4. **Ask for help.** If you encounter issues, consult the troubleshooting sections in each lab or reach out to the demo maintainers.

## Common Gotchas

Throughout these labs, watch out for these known issues:

1. **Python version:** The `confluent-kafka` library will fail to install on Python 3.12+. Always use Python 3.11.

2. **uvx PATH issue:** Bob cannot find `uvx` unless `.bob/mcp.json` uses the absolute path to the `uvx` binary (typically `/Users/<username>/.local/bin/uvx` on macOS).

3. **Flink SQL column names:** The maintenance anomaly alert schema uses `timestamp`, not `detectedAt`. Your Flink SQL must match the schema exactly.

4. **Agent model availability:** If your watsonx Orchestrate instance doesn't have `ibm/granite-3-8b-instruct`, use the default available model (often `groq/openai/gpt-oss-120b`).

5. **API key rotation:** If you accidentally expose a watsonx Orchestrate API key in chat or terminal output, rotate it immediately before proceeding.

## Support and Feedback

For questions, issues, or suggestions:
- Open an issue in this repository
- Contact the demo maintainers
- Consult the IBM watsonx Orchestrate documentation

---

**Ready to begin?** Start with [Lab 1: Confluent Cloud Setup](lab1-confluent-setup/README.md).