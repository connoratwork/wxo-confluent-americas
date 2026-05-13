# Lab Structure Documentation

This document describes the organization of lab content for the **ICU Patient Vitals Monitoring System**.

## 🏥 Healthcare Labs Overview

The healthcare labs focus on ICU vitals monitoring with watsonx Orchestrate integration.

### Lab Structure

```
patient-vitals-monitoring/
├── README.md                          # Main project documentation
├── Healthcare_README.md               # Detailed healthcare overview
├── Healthcare_DEPLOYMENT_GUIDE.md     # Complete deployment guide
├── labs/                              # Hands-on workshops
│   ├── README.md                      # Labs overview
│   ├── LAB_STRUCTURE.md              # This file
│   ├── lab1-confluent-setup/         # ICU vitals infrastructure setup
│   │   └── README.md
│   ├── lab2-testing-vitals-scenarios/ # Testing ICU vitals scenarios
│   │   └── README.md
│   └── lab3-watsonx-agent-integration/ # AI-powered clinical decision support
│       └── README.md
├── config/                            # Environment configuration
├── consumers/                         # Alert consumers and agent integration
├── producers/                         # Synthetic vitals producers
├── schemas/                           # JSON schemas for vitals and alerts
├── sql/                               # Flink SQL queries
├── watsonx-agent/                    # Agent knowledge and tools
└── [other directories]
```

## 📚 Lab Sequence

### Lab 1: Complete Confluent Cloud Setup for ICU Vitals
**Duration:** 90-120 minutes | **Difficulty:** Intermediate

Build the complete ICU vitals monitoring infrastructure:
- Create Kafka topics for critical vitals, standard vitals, and alerts
- Register JSON schemas for healthcare event validation
- Set up Flink compute resources
- Create Flink SQL tables over streaming data
- Deploy critical vitals alert detection logic

**Location:** `labs/lab1-confluent-setup/README.md`

### Lab 2: Testing ICU Vitals Scenarios
**Duration:** 45-60 minutes | **Difficulty:** Beginner-Intermediate

Test your ICU monitoring system with realistic scenarios:
- Run the synthetic vitals producer
- Generate normal, deteriorating, and critical patient states
- Inspect vitals messages in Kafka
- Consume and verify alert output
- Tune producer anomaly rates and simulation settings

**Location:** `labs/lab2-testing-vitals-scenarios/README.md`


### Lab 3: watsonx Orchestrate Agent Integration for ICU Vitals
**Duration:** 60-90 minutes | **Difficulty:** Intermediate

Integrate AI-powered clinical decision support with your vitals monitoring pipeline:
- Create and configure a watsonx Orchestrate agent
- Upload clinical knowledge base (thresholds, interventions, notifications)
- Extract integration credentials for API access
- Configure Python consumer for agent integration
- Test end-to-end workflow with agent-enriched alerts
- Validate AI-generated clinical recommendations

**Location:** `labs/lab3-watsonx-agent-integration/README.md`

## 🔑 Key Components

### 1. **Topics and Schemas**
- **Input Topics**:
  - `icu.vitals.critical` - High-frequency vitals (1-5s intervals)
  - `icu.vitals.standard` - Standard vitals (15-60s intervals)
- **Output Topics**:
  - `icu.vitals.alerts` - Critical condition alerts
  - `icu.vitals.alerts.enriched` - AI-enriched alerts with recommendations

### 2. **Schemas**
- `icu-vitals-critical.schema.json` - Critical vitals schema
- `icu-vitals-standard.schema.json` - Standard vitals schema
- `vitals-alert.schema.json` - Alert schema
- `vitals-alert-enriched.schema.json` - Enriched alert schema
- `vitals-alert-agent-input.schema.json` - Agent input schema
- `vitals-alert-agent-response.schema.json` - Agent response schema

### 3. **Flink SQL Queries**
- `01_create_critical_vitals_table.sql` - Critical vitals table
- `02_create_standard_vitals_table.sql` - Standard vitals table
- `03_create_alerts_table.sql` - Alerts output table
- `04_critical_vitals_detection.sql` - Alert detection logic

### 4. **Python Applications**
- **Producers**: `synthetic_vitals_producer.py` - Generate synthetic ICU vitals
- **Consumers**:
  - `vitals_consumer.py` - Basic alert consumer
  - `vitals_alert_agent_consumer.py` - watsonx agent consumer
  - `enriched_alert_producer.py` - Enriched alert producer

### 5. **watsonx Agent**
- **Knowledge Base**: Clinical thresholds, intervention guidelines, notification rules
- **Tools**: Patient demographics, vital signs baseline, recent encounters, medications, diagnoses

## 🎯 Using the Labs

### Getting Started
1. Start with `labs/README.md` for overview
2. Follow `labs/lab1-confluent-setup/README.md` to build infrastructure
3. Continue with `labs/lab2-testing-vitals-scenarios/README.md` to test
4. Complete `labs/lab3-watsonx-agent-integration/README.md` for AI-powered clinical decision support

### File References
All labs reference files in the parent directory structure:
- Schemas: `../schemas/`
- SQL: `../sql/flink/`
- Producers: `../producers/`
- Consumers: `../consumers/`
- Agent: `../watsonx-agent/`

## ✅ Verification

To verify proper setup:
- All Kafka topics created with correct schemas
- Flink tables created and queries deployed
- Producer successfully generates vitals data
- Consumer receives and processes alerts
- watsonx Orchestrate agent configured with clinical knowledge
- Agent integration enriches alerts with AI-powered clinical recommendations
- Enriched alerts published to output topic with schema validation

## 📝 Important Notes

1. **Independent System**: This is a standalone ICU vitals monitoring system
2. **No External Dependencies**: All required files are in this directory
3. **Self-Contained Labs**: Labs reference only files within this project
4. **Production-Ready**: Follows healthcare compliance and security best practices

---

**Last Updated**: 2026-05-13
**Maintained By**: Healthcare Informatics Team