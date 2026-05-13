# Part 1: Confluent Cloud Event Processing Labs for Healthcare

Hands-on labs for building a real-time ICU vitals monitoring and alerting system using Confluent Cloud, Kafka, Schema Registry, and Flink SQL.

## 🎯 Overview

These labs guide you through building a **production-style healthcare streaming system** that ingests synthetic ICU vital signs, detects critical patient conditions in real time, and produces alert events for downstream clinical workflows.

## 📚 Labs

### [Lab 1: Complete Confluent Cloud Setup for ICU Vitals](lab1-confluent-setup/README.md)
**Duration:** 90-120 minutes | **Difficulty:** Intermediate

Build the complete ICU vitals monitoring infrastructure in Confluent Cloud:
- ✅ Create Kafka topics for critical vitals, standard vitals, and alerts
- ✅ Register JSON schemas for healthcare event validation
- ✅ Set up Flink compute resources
- ✅ Create Flink SQL tables over streaming data
- ✅ Deploy critical vitals alert detection logic

**What you'll build:**
- Input topic: `icu.vitals.critical`
- Input topic: `icu.vitals.standard`
- Output topic: `icu.vitals.alerts`
- Flink SQL tables and continuous alert query
- End-to-end vitals alerting pipeline

**End result:** A working healthcare event pipeline that continuously monitors ICU vitals and generates alerts when patient readings cross clinical thresholds.

---

### [Lab 2: Testing ICU Vitals Scenarios](lab2-testing-vitals-scenarios/README.md)
**Duration:** 45-60 minutes | **Difficulty:** Beginner-Intermediate

Test your ICU monitoring system with realistic scenarios:
- ✅ Run the synthetic vitals producer
- ✅ Generate normal, deteriorating, and critical patient states
- ✅ Inspect vitals messages in Kafka
- ✅ Consume and verify alert output
- ✅ Tune producer anomaly rates and simulation settings

**What you'll test:**
- Continuous vitals generation for multiple ICU patients
- Critical alerting for heart rate, oxygen saturation, blood pressure, temperature, and respiratory rate
- Kafka topic flow from producer to Flink output
- Real-time monitoring behavior under changing patient conditions

**End result:** Verified alerting behavior with a clear understanding of how simulation settings and alert thresholds affect downstream results.

---

### [Lab 3: watsonx Orchestrate Agent Integration](lab3-watsonx-agent-integration/README.md)
**Duration:** 60-90 minutes | **Difficulty:** Advanced

Extend alerting with AI-assisted clinical decision support:
- ✅ Set up watsonx.data tables for patient medical records
- ✅ Create and configure watsonx Orchestrate agent
- ✅ Connect agent to watsonx.data query tools
- ✅ Upload clinical knowledge base documents
- ✅ Deploy enriched alert consumer pipeline
- ✅ Test and validate agent responses

**What you'll build:**
- watsonx.data Iceberg tables with patient demographics, vitals history, encounters, medications, and diagnoses
- watsonx Orchestrate agent with 5 SQL query tools
- Clinical knowledge base with thresholds, interventions, and notification rules
- Consumer application integrating Kafka alerts with watsonx agent
- Output topic: `icu.vitals.alerts.enriched` with AI-enhanced recommendations

**End result:** A complete AI-powered clinical decision support system that enriches real-time alerts with patient context, baseline comparisons, medication analysis, and evidence-based recommendations.

---

## 🎓 Learning Path

```text
┌─────────────────────────────────────────────────────────────┐
│  Lab 1: Confluent Cloud Setup (90-120 min)                 │
│  ├─ Create topics and schemas                              │
│  ├─ Create Flink tables                                    │
│  ├─ Deploy alert detection SQL                             │
│  └─ Verify infrastructure                                  │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│  Lab 2: Testing ICU Vitals Scenarios (45-60 min)           │
│  ├─ Run synthetic producer                                 │
│  ├─ Observe streaming vitals                               │
│  ├─ Verify alert output                                    │
│  └─ Tune simulation settings                               │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│  Lab 3: watsonx Integration                                │
│  ├─ Create clinical decision support agent                 │
│  ├─ Add watsonx.data tools                                 │
│  ├─ Upload clinical knowledge                              │
│  └─ Publish enriched alerts                                │
└─────────────────────────────────────────────────────────────┘
```

## 📋 Prerequisites

### Required
- Confluent Cloud account
- Python 3.9 or higher
- Terminal or command-line access
- Access to this repository

### Recommended Knowledge
- Basic Kafka concepts
- Basic SQL queries
- JSON data format
- General understanding of event streaming

### Helpful but Not Required
- Flink SQL experience
- Clinical monitoring domain knowledge
- watsonx Orchestrate familiarity

## 🏗️ What You'll Build

### Architecture

```text
┌───────────────────────────────────────────────────────────────────────┐
│                          Confluent Cloud                              │
│                                                                       │
│  ┌─────────────────────────────────────────────────────────────────┐  │
│  │ Topic: icu.vitals.critical                                     │  │
│  │ • High-frequency heart rate, SpO2, and blood pressure          │  │
│  │ • JSON Schema validation                                       │  │
│  │ • Synthetic ICU patient telemetry                              │  │
│  └──────────────────────────────┬──────────────────────────────────┘  │
│                                 │                                     │
│  ┌──────────────────────────────▼──────────────────────────────────┐  │
│  │ Topic: icu.vitals.standard                                     │  │
│  │ • Temperature, respiratory rate, end-tidal CO2                │  │
│  │ • Lower-frequency monitoring data                              │  │
│  └──────────────────────────────┬──────────────────────────────────┘  │
│                                 │                                     │
│                                 ▼                                     │
│  ┌─────────────────────────────────────────────────────────────────┐  │
│  │ Flink SQL Alert Detection                                      │  │
│  │ • Streaming tables over vitals topics                          │  │
│  │ • Event time and watermark handling                            │  │
│  │ • Threshold-based alert detection                              │  │
│  └──────────────────────────────┬──────────────────────────────────┘  │
│                                 │                                     │
│                                 ▼                                     │
│  ┌─────────────────────────────────────────────────────────────────┐  │
│  │ Topic: icu.vitals.alerts                                       │  │
│  │ • Critical and high-priority alerts                            │  │
│  │ • Structured output for downstream consumers                   │  │
│  └─────────────────────────────────────────────────────────────────┘  │
└───────────────────────────────────────────────────────────────────────┘
         ▲                                              │
         │                                              │
    [Producer]                                     [Consumer]
    Python app                                     Python app / Agent app
```

### Business Problem

In ICU and step-down care settings, clinicians need immediate visibility into deteriorating patient vitals. A streaming alert pipeline helps:

- detect hypoxemia, hypotension, hypertensive crisis, arrhythmia signals, and fever in real time
- reduce delay between device telemetry and action
- route alerts into downstream decision-support systems
- create a reusable pattern for healthcare streaming analytics

## 🎯 Learning Objectives

By completing these labs, you will be able to:

### Technical Skills
- ✅ Create healthcare-focused Kafka topics and schemas
- ✅ Use Schema Registry for event validation
- ✅ Build Flink SQL tables on streaming healthcare data
- ✅ Configure event-time processing and watermarks
- ✅ Implement threshold-based alert generation
- ✅ Run Python producers and consumers against Confluent Cloud
- ✅ Validate end-to-end streaming pipelines

### Domain Skills
- ✅ Understand common ICU monitoring thresholds
- ✅ Distinguish high-frequency and standard-frequency telemetry
- ✅ Relate vitals anomalies to alerting severity
- ✅ Evaluate stream processing patterns for clinical monitoring

### System Design
- ✅ Separate raw telemetry from derived alert streams
- ✅ Model healthcare data with JSON schemas
- ✅ Prepare downstream topics for agent-based enrichment
- ✅ Think through scalability and observability considerations

## 📊 Expected Outcomes

### After Lab 1
- ✅ Confluent topics and schemas created
- ✅ Flink SQL tables available
- ✅ Alert generation query deployed
- ✅ Infrastructure ready for test data

### After Lab 2
- ✅ Continuous ICU vitals flowing into Kafka
- ✅ Alerts visible in Kafka and Confluent Cloud
- ✅ Confidence in end-to-end stream processing behavior
- ✅ Understanding of how to tune simulation and validation

### After Lab 3
- ✅ Enriched alerts with patient context and clinical recommendations
- ✅ watsonx Orchestrate agent integration
- ✅ End-to-end AI-powered healthcare decision support system

## 🚀 Getting Started

1. Start with [Lab 1](lab1-confluent-setup/README.md) to build the core infrastructure
2. Continue with [Lab 2](lab2-testing-vitals-scenarios/README.md) to run and validate scenarios
3. Complete [Lab 3](lab3-watsonx-agent-integration/README.md) for AI-powered clinical decision support

Each lab includes:
- clear objectives
- step-by-step instructions
- checkpoints
- troubleshooting guidance
- links back to implementation files in the parent directory

## 💡 Tips for Success

1. Follow the labs in order
2. Keep your Confluent credentials and topic names handy
3. Use the provided schemas and SQL files from the parent directory
4. Verify each checkpoint before moving on
5. Start with the default producer settings before tuning simulation rates

## 🔗 Additional Resources

### Project Documentation
- [Healthcare project README](../Healthcare_README.md)
- [Deployment guide](../Healthcare_DEPLOYMENT_GUIDE.md)
- [Flink execution guide](../sql/flink/EXECUTION_GUIDE.md)
- [Producer docs](../producers/README.md)
- [Consumer docs](../consumers/README.md)
- [watsonx Agent docs](../watsonx-agent/README.md)

### Platform Documentation
- [Confluent Cloud Documentation](https://docs.confluent.io/cloud/current/overview.html)
- [Flink SQL Reference](https://docs.confluent.io/cloud/current/flink/reference/overview.html)
- [Schema Registry Guide](https://docs.confluent.io/platform/current/schema-registry/index.html)
- [Python Client Docs](https://docs.confluent.io/kafka-clients/python/current/overview.html)

## 📝 Feedback

If you improve these labs or adapt them for your environment, update the relevant README files and supporting content.

---

**Ready to start?** → [Begin Lab 1: Complete Confluent Cloud Setup for ICU Vitals](lab1-confluent-setup/README.md)