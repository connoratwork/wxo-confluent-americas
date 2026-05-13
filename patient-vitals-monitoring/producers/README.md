# ICU Vitals Data Producer

Python-based synthetic data producer for generating realistic ICU patient vital signs data and streaming to Confluent Kafka topics.

## 🎯 Overview

This producer simulates real-time vital signs monitoring for multiple ICU patients, generating:
- **Critical Vitals** (1-5 second intervals): Heart rate, oxygen saturation, blood pressure
- **Standard Vitals** (15-60 second intervals): Temperature, respiratory rate, end-tidal CO2

## 📋 Features

- **Realistic Data Generation**: Uses statistical distributions based on medical norms
- **Patient Simulation**: Configurable number of patients with different conditions
- **Anomaly Injection**: Configurable rate of abnormal readings to trigger alerts
- **Dynamic Conditions**: Patient conditions evolve over time (normal → deteriorating → critical)
- **Schema Compliance**: Generates data matching JSON schemas
- **Production Ready**: Includes error handling, logging, and delivery callbacks

## 🚀 Quick Start

### 1. Install Dependencies

```bash
cd confluent-healthcare/producers
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
# Copy the example configuration
cp ../config/.env.example ../config/.env

# Edit .env with your Confluent Cloud credentials
nano ../config/.env
```

Required configuration:
```env
BOOTSTRAP_SERVERS=your-cluster.confluent.cloud:9092
SASL_USERNAME=your-api-key
SASL_PASSWORD=your-api-secret

CRITICAL_VITALS_TOPIC=icu.vitals.critical
STANDARD_VITALS_TOPIC=icu.vitals.standard

NUM_PATIENTS=10
CRITICAL_VITALS_INTERVAL=3
STANDARD_VITALS_INTERVAL=30
ANOMALY_RATE=0.05
```

### 3. Run the Producer

```bash
python synthetic_vitals_producer.py
```

## 📊 Data Generation Details

### Critical Vitals (High Frequency)

Generated every 1-5 seconds per patient:

**Heart Rate**
- Normal range: 60-100 bpm
- Critical thresholds: <40 or >120 bpm
- Sources: ECG, pulse oximeter

**Oxygen Saturation (SpO2)**
- Normal range: 95-100%
- Critical threshold: <90%
- Includes FiO2 (fraction of inspired oxygen)

**Blood Pressure**
- Normal range: 90-140/60-90 mmHg
- Critical thresholds: <90 or >180 systolic
- Methods: invasive, non-invasive

### Standard Vitals (Lower Frequency)

Generated every 15-60 seconds per patient:

**Temperature**
- Normal range: 36.5-37.5°C
- Critical thresholds: <35 or >39°C
- Sites: oral, tympanic, temporal, core

**Respiratory Rate**
- Normal range: 12-20 breaths/min
- Critical thresholds: <8 or >30 breaths/min
- Ventilation modes: spontaneous, assisted, CPAP, BiPAP

**End-Tidal CO2 (EtCO2)**
- Normal range: 35-45 mmHg
- Critical thresholds: <30 or >50 mmHg

## 🏥 Patient Simulation

### Patient Profiles

Each simulated patient has:
- Unique patient ID (MRN format)
- Encounter ID
- Device ID
- ICU location (unit, room, bed)
- Baseline vitals
- Current condition

### Patient Conditions

**Normal (60%)**
- Vitals within normal ranges
- Minimal variation
- Occasional minor anomalies

**Deteriorating (30%)**
- Vitals trending toward abnormal
- Increased variation
- More frequent anomalies

**Critical (10%)**
- Vitals in critical ranges
- High variation
- Frequent anomalies triggering alerts

Conditions evolve dynamically during simulation to create realistic scenarios.

## 🎛️ Configuration Options

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `NUM_PATIENTS` | 10 | Number of simulated ICU patients |
| `CRITICAL_VITALS_INTERVAL` | 3 | Seconds between critical vitals |
| `STANDARD_VITALS_INTERVAL` | 30 | Seconds between standard vitals |
| `ANOMALY_RATE` | 0.05 | Percentage of anomalous readings (0.0-1.0) |
| `LOG_LEVEL` | INFO | Logging level (DEBUG, INFO, WARNING, ERROR) |

### Simulation Modes

Adjust `ANOMALY_RATE` for different scenarios:
- **Normal Operations**: 0.02-0.05 (2-5% anomalies)
- **Stress Testing**: 0.10-0.20 (10-20% anomalies)
- **Alert Validation**: 0.30+ (30%+ anomalies)

## 📈 Message Format Examples

### Critical Vitals Message

```json
{
  "patientId": "MRN123456",
  "encounterId": "ENC8A7B9C0D",
  "timestamp": "2026-04-28T17:15:30.123Z",
  "deviceId": "MON5678",
  "location": {
    "unit": "ICU-A",
    "room": "142",
    "bed": "A"
  },
  "criticalVitals": {
    "heartRate": {
      "value": 78.5,
      "unit": "bpm",
      "status": "normal",
      "source": "ECG"
    },
    "oxygenSaturation": {
      "value": 97.2,
      "unit": "%",
      "status": "normal",
      "fiO2": 21
    },
    "bloodPressure": {
      "systolic": 122.3,
      "diastolic": 78.1,
      "mean": 92.8,
      "unit": "mmHg",
      "status": "normal",
      "method": "non-invasive"
    }
  },
  "metadata": {
    "dataQuality": "good",
    "signalStrength": 95
  }
}
```

### Standard Vitals Message

```json
{
  "patientId": "MRN123456",
  "encounterId": "ENC8A7B9C0D",
  "timestamp": "2026-04-28T17:15:30.123Z",
  "deviceId": "MON5678",
  "location": {
    "unit": "ICU-A",
    "room": "142",
    "bed": "A"
  },
  "standardVitals": {
    "temperature": {
      "value": 37.1,
      "unit": "C",
      "status": "normal",
      "site": "temporal"
    },
    "respiratoryRate": {
      "value": 16.2,
      "unit": "breaths/min",
      "status": "normal",
      "ventilationMode": "spontaneous"
    },
    "endTidalCO2": {
      "value": 38.5,
      "unit": "mmHg",
      "status": "normal"
    }
  },
  "metadata": {
    "dataQuality": "good",
    "batteryLevel": 87
  }
}
```

## 🔍 Monitoring

### Producer Logs

The producer outputs colored logs with:
- Patient initialization details
- Message production statistics
- Condition changes
- Delivery confirmations/errors

Example output:
```
2026-04-28 13:15:30 - INFO - Initialized producer for 10 patients
2026-04-28 13:15:30 - INFO - Patient MRN123456 - ICU-A 142A - Condition: normal
2026-04-28 13:15:33 - INFO - Produced 10 critical vitals, 0 standard vitals
2026-04-28 13:16:00 - INFO - Produced 100 critical vitals, 10 standard vitals
2026-04-28 13:16:15 - INFO - Patient MRN789012 condition changed: normal -> deteriorating
```

### Debug Mode

Enable detailed logging:
```bash
export LOG_LEVEL=DEBUG
python synthetic_vitals_producer.py
```

## 🧪 Testing

### Verify Topic Creation

```bash
# List topics
confluent kafka topic list

# Describe topics
confluent kafka topic describe icu.vitals.critical
confluent kafka topic describe icu.vitals.standard
```

### Consume Messages

```bash
# Consume critical vitals
confluent kafka topic consume icu.vitals.critical --from-beginning

# Consume standard vitals
confluent kafka topic consume icu.vitals.standard --from-beginning
```

## 🛠️ Troubleshooting

### Connection Issues

**Problem**: Cannot connect to Kafka cluster
```
Failed to produce: Local: Broker transport failure
```

**Solution**: Verify credentials and network connectivity
```bash
# Test connection
confluent kafka cluster describe

# Check environment variables
echo $BOOTSTRAP_SERVERS
echo $SASL_USERNAME
```

### Schema Validation Errors

**Problem**: Messages don't match schema
```
Schema validation failed
```

**Solution**: Verify schema files match the generated data structure
```bash
# Validate JSON against schema
python -c "import json, jsonschema; ..."
```

### Performance Issues

**Problem**: Producer lag or slow message delivery

**Solutions**:
- Reduce `NUM_PATIENTS`
- Increase `CRITICAL_VITALS_INTERVAL`
- Check network latency
- Monitor Kafka cluster metrics

## 📚 Related Documentation

- [Confluent Kafka Python Client](https://docs.confluent.io/kafka-clients/python/current/overview.html)
- [JSON Schema Specification](https://json-schema.org/)
- [ICU Vitals Monitoring Standards](../docs/MEDICAL_THRESHOLDS.md)
- [Flink SQL Processing](../sql/flink/README.md)

## 🤝 Contributing

When adding new vital signs:
1. Update the schema in `../schemas/`
2. Add generator method in `VitalsGenerator` class
3. Update message generation methods
4. Add tests
5. Update documentation

## 📝 License

Educational and demonstration purposes.

---

**Questions?** Check the main [Healthcare README](../README.md) or open an issue.