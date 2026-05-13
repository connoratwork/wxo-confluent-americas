# Healthcare Vitals Monitoring System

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
   # Follow docs/SETUP_GUIDE.md for cluster setup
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
   python vitals_alert_consumer.py
   ```

## 📁 Project Structure

```
confluent-healthcare/
├── schemas/              # JSON schemas for Kafka topics
├── sql/
│   ├── iceberg/         # EMR table DDL scripts
│   └── flink/           # Stream processing queries
├── producers/           # Synthetic data generators
├── consumers/           # Alert consumers and processors
├── watsonx-agent/       # Agent configuration and tools
├── config/              # Configuration files
├── tests/               # Test scripts and data
└── docs/                # Documentation
```

## 📚 Documentation

- [Setup Guide](docs/SETUP_GUIDE.md) - Detailed deployment instructions
- [Architecture](docs/ARCHITECTURE.md) - System architecture details
- [Medical Thresholds](docs/MEDICAL_THRESHOLDS.md) - Clinical threshold reference
- [watsonx Integration](docs/WATSONX_INTEGRATION.md) - Agent integration guide

## 🔐 Security & Compliance

- **HIPAA Compliant**: Encryption at rest and in transit
- **Access Control**: RBAC with least privilege
- **Audit Logging**: All data access logged
- **Data Retention**: Configurable (default 7 days for vitals)

## 📊 Monitoring

Key metrics tracked:
- Vitals ingestion rate
- Alert generation rate
- Alert-to-notification latency
- Agent response time
- Consumer lag

## 🧪 Testing

```bash
cd tests
python test_vitals_producer.py
python test_alert_consumer.py
```

## 📝 License

Educational and demonstration purposes.

---

**Built with Confluent Cloud** | **Powered by watsonx**