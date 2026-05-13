# ICU Patient Vitals Monitoring System

Real-time ICU patient vitals monitoring system using Confluent Kafka, Flink SQL, and watsonx Orchestrate.

## 🏥 Overview

This system monitors ICU patient vitals in real-time, detects critical conditions, and provides AI-powered intervention recommendations through watsonx Orchestrate integration with patient history from watsonx.data.

## 🏗️ Architecture

```
ICU Devices → Python Producer → Kafka Topics → Flink SQL → Alerts → watsonx Agent → Medical Staff
                                                              ↓
                                                    watsonx.data (Patient History)
```

### Components

- **Kafka Topics**: 
  - `icu.vitals.critical` - High-frequency vitals (1-5s intervals)
  - `icu.vitals.standard` - Standard vitals (15-60s intervals)
  - `icu.vitals.alerts` - Critical condition alerts
  - `icu.vitals.alerts.enriched` - AI-enriched alerts with recommendations

- **Flink SQL**: Real-time stream processing for anomaly detection
- **watsonx.data**: Apache Iceberg tables for EMR data
- **watsonx Orchestrate**: AI agent for intervention recommendations

## 📊 Critical Thresholds

| Vital Sign | Alert Threshold | Severity |
|------------|-----------------|----------|
| Heart Rate | <40 or >120 bpm | Critical |
| O2 Saturation | <90% | Critical |
| BP Systolic | <90 or >180 mmHg | Critical |
| Temperature | <35 or >39°C | High |
| Respiratory Rate | <8 or >30 /min | High |

## 🚀 Quick Start

### Prerequisites

- Confluent Cloud account
- Python 3.9+
- watsonx.data access
- watsonx Orchestrate access

### Setup

1. **Configure Confluent Cloud**
   ```bash
   # Follow Healthcare_DEPLOYMENT_GUIDE.md for cluster setup
   ```

2. **Install Dependencies**
   ```bash
   cd producers
   pip install -r requirements.txt
   
   cd ../consumers
   pip install -r requirements.txt
   ```

3. **Configure Environment**
   ```bash
   cp config/.env.example config/.env
   # Edit config/.env with your credentials
   ```

4. **Create Iceberg Tables**
   ```bash
   # Execute SQL scripts in sql/iceberg/ directory
   ```

5. **Deploy Flink Queries**
   ```bash
   # Execute SQL scripts in sql/flink/ directory
   # See sql/flink/EXECUTION_GUIDE.md for details
   ```

### Running the System

1. **Start Vitals Producer**
   ```bash
   cd producers
   python synthetic_vitals_producer.py
   ```

2. **Start Alert Consumer**
   ```bash
   cd consumers
   python vitals_consumer.py
   ```

3. **Start watsonx Agent Consumer** (Optional)
   ```bash
   cd consumers
   python vitals_alert_agent_consumer.py
   ```

## 📁 Project Structure

```
patient-vitals-monitoring/
├── README.md                          # This file
├── Healthcare_README.md               # Detailed healthcare documentation
├── Healthcare_DEPLOYMENT_GUIDE.md     # Complete deployment guide
├── config/                            # Configuration files
│   ├── .env.example                   # Environment template
│   └── .env                           # Your configuration (not in git)
├── schemas/                           # JSON schemas for Kafka topics
│   ├── icu-vitals-critical.schema.json
│   ├── icu-vitals-standard.schema.json
│   ├── vitals-alert.schema.json
│   ├── vitals-alert-enriched.schema.json
│   ├── vitals-alert-agent-input.schema.json
│   ├── vitals-alert-agent-response.schema.json
│   └── README.md
├── sql/                               # SQL queries
│   ├── iceberg/                       # EMR table DDL scripts
│   │   ├── 01_patient_demographics.sql
│   │   ├── 02_encounters.sql
│   │   ├── 03_04_05_remaining_tables.sql
│   │   ├── 06_vital_signs_history.sql
│   │   └── README.md
│   └── flink/                         # Stream processing queries
│       ├── 01_create_critical_vitals_table.sql
│       ├── 02_create_standard_vitals_table.sql
│       ├── 03_create_alerts_table.sql
│       ├── 04_critical_vitals_detection.sql
│       └── EXECUTION_GUIDE.md
├── producers/                         # Synthetic data generators
│   ├── synthetic_vitals_producer.py   # Main vitals producer
│   ├── setup_topics.py                # Topic creation utility
│   ├── requirements.txt
│   └── README.md
├── consumers/                         # Alert consumers and processors
│   ├── vitals_consumer.py             # Basic alert consumer
│   ├── vitals_alert_agent_consumer.py # watsonx agent consumer
│   ├── enriched_alert_producer.py     # Enriched alert producer
│   ├── wxo_healthcare_client.py       # watsonx Orchestrate client
│   ├── alert_payload_builder.py       # Agent payload builder
│   ├── agent_response_validator.py    # Response validator
│   ├── requirements.txt
│   └── README.md
├── watsonx-agent/                     # Agent configuration and tools
│   ├── README.md
│   ├── knowledge/                     # Clinical knowledge base
│   │   ├── clinical-thresholds.md
│   │   ├── intervention-guidelines.md
│   │   ├── notification-rules.md
│   │   └── README.md
│   └── tools/                         # watsonx.data query tools
│       ├── 01_query_patient_demographics.json
│       ├── 02_query_vital_signs_baseline.json
│       ├── 03_query_recent_encounters.json
│       ├── 04_query_active_medications.json
│       ├── 05_query_diagnoses_history.json
│       ├── README.md
│       └── SETUP_GUIDE.md
├── labs/                              # Hands-on workshops
│   ├── README.md                      # Labs overview
│   ├── LAB_STRUCTURE.md               # Lab organization
│   ├── lab1-confluent-setup/          # Infrastructure setup
│   │   └── README.md
│   └── lab2-testing-vitals-scenarios/ # Testing scenarios
│       └── README.md
├── tests/                             # Test scripts and data
│   └── test_data/
└── docs/                              # Additional documentation
```

## 📚 Documentation

- [Healthcare README](Healthcare_README.md) - System overview
- [Deployment Guide](Healthcare_DEPLOYMENT_GUIDE.md) - Detailed deployment instructions
- [Labs Overview](labs/README.md) - Hands-on workshops
- [Lab 1: Confluent Setup](labs/lab1-confluent-setup/README.md) - Infrastructure setup
- [Lab 2: Testing Scenarios](labs/lab2-testing-vitals-scenarios/README.md) - Testing guide
- [Flink Execution Guide](sql/flink/EXECUTION_GUIDE.md) - Flink SQL deployment
- [Producers README](producers/README.md) - Producer documentation
- [Consumers README](consumers/README.md) - Consumer documentation
- [watsonx Agent README](watsonx-agent/README.md) - Agent integration guide
- [Schemas README](schemas/README.md) - Schema documentation

## 🎓 Learning Path

Follow the labs in order for a complete learning experience:

1. **[Lab 1: Complete Confluent Cloud Setup](labs/lab1-confluent-setup/README.md)** (90-120 min)
   - Create Kafka topics and schemas
   - Set up Flink compute resources
   - Deploy alert detection logic

2. **[Lab 2: Testing ICU Vitals Scenarios](labs/lab2-testing-vitals-scenarios/README.md)** (45-60 min)
   - Run synthetic vitals producer
   - Generate realistic patient scenarios
   - Verify alert generation

3. **watsonx Agent Integration** (Advanced)
   - Configure watsonx Orchestrate agent
   - Set up watsonx.data tools
   - Deploy enriched alert pipeline

## 🔐 Security & Compliance

- **HIPAA Compliant**: Encryption at rest and in transit
- **Access Control**: RBAC with least privilege
- **Audit Logging**: All data access logged
- **Data Retention**: Configurable (default 7 days for vitals)
- **PHI Protection**: No PII in Kafka topics (uses patient IDs only)

## 📊 Monitoring

Key metrics tracked:
- Vitals ingestion rate (messages/sec)
- Alert generation rate
- Alert-to-notification latency
- Agent response time
- Consumer lag
- Flink job health

## 🧪 Testing

```bash
# Test vitals producer
cd producers
python synthetic_vitals_producer.py --test-mode

# Check alerts topic
cd consumers
python check_alerts_topic.py

# Check enriched alerts
python check_enriched_topic.py

# Test consumer
python test_consumer.py
```

## 🎯 Use Cases

### Critical Care Monitoring
- Real-time ICU vitals monitoring
- Early warning system for patient deterioration
- Automated clinical decision support

### Step-Down Units
- Continuous monitoring for high-risk patients
- Reduced nurse-to-patient ratio support
- Proactive intervention recommendations

### Telemedicine
- Remote patient monitoring
- Virtual ICU support
- Multi-facility monitoring

## 🔧 Configuration

### Environment Variables

Copy `config/.env.example` to `config/.env` and configure:

```bash
# Confluent Cloud
BOOTSTRAP_SERVERS=your-cluster.confluent.cloud:9092
SASL_USERNAME=your-api-key
SASL_PASSWORD=your-api-secret

# Schema Registry
SCHEMA_REGISTRY_URL=https://your-sr.confluent.cloud
SCHEMA_REGISTRY_API_KEY=your-sr-key
SCHEMA_REGISTRY_API_SECRET=your-sr-secret

# watsonx Orchestrate (Optional)
WXO_API_KEY=your-wxo-key
WXO_AGENT_ID=your-agent-id
WXO_BASE_URL=https://your-wxo-instance.com

# watsonx.data (Optional)
WATSONX_DATA_URL=your-watsonx-data-url
WATSONX_DATA_API_KEY=your-data-key
```

## 🚨 Troubleshooting

### Producer Issues
- Check Confluent Cloud connectivity
- Verify topic exists and has correct schema
- Check producer logs for errors

### Consumer Issues
- Verify consumer group configuration
- Check for consumer lag in Confluent Cloud
- Ensure correct schema registry configuration

### Flink Issues
- Check Flink job status in Confluent Cloud
- Verify table definitions match schemas
- Review Flink job logs for errors

### Agent Issues
- Verify watsonx Orchestrate credentials
- Check agent configuration and tools
- Review agent response validation logs

## 📝 License

Educational and demonstration purposes.

## 🤝 Support

For questions or issues:
1. Check the [Healthcare Deployment Guide](Healthcare_DEPLOYMENT_GUIDE.md)
2. Review the [Labs](labs/README.md)
3. Consult component-specific READMEs

---

**Built with Confluent Cloud** | **Powered by watsonx** | **Healthcare-Grade Monitoring**