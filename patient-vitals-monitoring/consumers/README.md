# ICU Vitals Consumer

Generic Python consumer for consuming vitals data produced by the [`synthetic_vitals_producer.py`](../producers/synthetic_vitals_producer.py:1).

## Overview

This directory contains multiple consumer applications:

### Basic Vitals Consumer ([`vitals_consumer.py`](vitals_consumer.py:1))
Subscribes to Kafka topics containing ICU patient vitals data and displays the information in a formatted, human-readable output. It supports:

- **Critical Vitals**: Heart rate, oxygen saturation, blood pressure (every 3 seconds)
- **Standard Vitals**: Temperature, respiratory rate, end-tidal CO2 (every 30 seconds)
- JSON deserialization from Kafka
- Graceful shutdown handling
- Configurable topic and consumer group
- Real-time vitals monitoring with status indicators
- Color-coded alerts (🔴 critical, 🟡 warning, 🟢 normal)

### AI-Powered Agent Consumer ([`vitals_alert_agent_consumer.py`](vitals_alert_agent_consumer.py:1))
Integrates with watsonx Orchestrate for AI-powered clinical decision support:

- Consumes vitals alerts from Kafka
- Invokes watsonx Orchestrate agent for clinical analysis
- Receives evidence-based intervention recommendations
- Publishes enriched alerts with AI insights
- Schema validation for agent responses

> **Setup Guide:** For complete watsonx agent integration, see [Lab 3: watsonx Agent Integration](../labs/lab3-watsonx-agent-integration/README.md)

## Prerequisites

- Python 3.8 or higher
- Access to Confluent Cloud cluster
- Configured `.env` file in `../config/` directory
- Running [`synthetic_vitals_producer.py`](../producers/synthetic_vitals_producer.py:1) to generate data

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Ensure your `.env` file is configured with:
   - `BOOTSTRAP_SERVERS`
   - `SASL_USERNAME`
   - `SASL_PASSWORD`
   - `CRITICAL_VITALS_TOPIC` (optional, defaults to `icu.vitals.critical`)
   - `STANDARD_VITALS_TOPIC` (optional, defaults to `icu.vitals.standard`)

## Usage

### Basic Usage - Standard Vitals

Consume from the default standard vitals topic:
```bash
python vitals_consumer.py
```

### Consume Critical Vitals

Consume from the critical vitals topic:
```bash
python vitals_consumer.py icu.vitals.critical
```

### Specify Custom Consumer Group

```bash
python vitals_consumer.py icu.vitals.standard my-consumer-group
```

### Using Environment Variables

Set the topic in your `.env` file:
```bash
STANDARD_VITALS_TOPIC=icu.vitals.standard
CRITICAL_VITALS_TOPIC=icu.vitals.critical
CONSUMER_GROUP_ID=vitals-consumer-group
```

Then run:
```bash
python vitals_consumer.py
```

## Output Format

### Critical Vitals Output

```
================================================================================
🔴 CRITICAL VITALS - Message #1
================================================================================
Patient ID:        MRN123456
Encounter ID:      ENCABC12345
Device ID:         MON1234
Timestamp:         2026-04-28T21:15:30.123456+00:00
Location:          ICU-A - Room 101A

🫀 Critical Vital Signs:
  🟢 Heart Rate:      72.5 bpm [NORMAL] (Source: ECG)
  🟢 O2 Saturation:   98.2% [NORMAL] (FiO2: 21%)
  🟢 Blood Pressure:  120.3/80.1 mmHg (MAP: 93.5) [NORMAL]
                     Method: non-invasive

📊 Data Quality:
  Quality:           good
  Signal Strength:   95%
================================================================================
```

### Standard Vitals Output

```
================================================================================
🟢 STANDARD VITALS - Message #1
================================================================================
Patient ID:        MRN123456
Encounter ID:      ENCABC12345
Device ID:         MON1234
Timestamp:         2026-04-28T21:15:30.123456+00:00
Location:          ICU-A - Room 101A

🌡️  Standard Vital Signs:
  🟢 Temperature:     37.0°C [NORMAL] (Site: oral)
  🟢 Respiratory:     16.2 breaths/min [NORMAL]
                     Ventilation: spontaneous
  🟢 End-Tidal CO2:   38.5 mmHg [NORMAL]

📊 Device Status:
  Data Quality:      good
  Battery Level:     85%
================================================================================
```

## Features

### Status Indicators

- 🔴 **Critical**: Values outside safe ranges requiring immediate attention
- 🟡 **Warning**: Values approaching concerning levels (high/low)
- 🟢 **Normal**: Values within expected ranges

### Automatic Message Type Detection

The consumer automatically detects whether a message contains:
- `criticalVitals` → Routes to critical vitals handler
- `standardVitals` → Routes to standard vitals handler
- Unknown format → Displays raw JSON for debugging

### Consumer Group Management

- Uses consumer groups for scalable consumption
- Supports offset management and auto-commit
- Configurable session timeout and commit intervals
- Multiple consumers can share the load

### Graceful Shutdown

- Handles `Ctrl+C` (SIGINT) and SIGTERM signals
- Properly closes consumer and commits offsets
- Displays total message count on exit

### Error Handling

- Catches and logs JSON deserialization errors
- Continues processing on individual message failures
- Displays raw message data for debugging

## Configuration Options

### Consumer Configuration

The consumer uses the following default settings:

- `auto.offset.reset`: `earliest` - Start from beginning if no offset exists
- `enable.auto.commit`: `True` - Automatically commit offsets
- `auto.commit.interval.ms`: `5000` - Commit every 5 seconds
- `session.timeout.ms`: `45000` - 45-second session timeout

### Customization

To modify consumer behavior, edit the `consumer_config` dictionary in [`vitals_consumer.py`](vitals_consumer.py:45):

```python
self.consumer_config = {
    'bootstrap.servers': os.getenv('BOOTSTRAP_SERVERS'),
    'security.protocol': 'SASL_SSL',
    'sasl.mechanisms': 'PLAIN',
    'sasl.username': os.getenv('SASL_USERNAME'),
    'sasl.password': os.getenv('SASL_PASSWORD'),
    'group.id': self.consumer_group_id,
    'auto.offset.reset': 'earliest',  # or 'latest'
    'enable.auto.commit': True,
    'auto.commit.interval.ms': 5000,
    'session.timeout.ms': 45000,
}
```

## Monitoring Multiple Topics

To consume from both topics simultaneously, run multiple instances:

```bash
# Terminal 1 - Standard vitals
python vitals_consumer.py icu.vitals.standard group-standard

# Terminal 2 - Critical vitals
python vitals_consumer.py icu.vitals.critical group-critical
```

## Troubleshooting

### No Messages Received

1. Verify the producer is running:
   ```bash
   cd ../producers
   python synthetic_vitals_producer.py
   ```

2. Check topic exists in Confluent Cloud UI

3. Verify `.env` configuration is correct

4. Check consumer group offset position:
   - Use Confluent Cloud UI to view consumer group lag
   - Try changing `auto.offset.reset` to `latest`

### Connection Issues

1. Verify network connectivity to Confluent Cloud
2. Check SASL credentials are correct
3. Ensure security protocol settings match cluster configuration
4. Verify bootstrap servers URL is correct

### Import Errors

If you see import errors for `confluent_kafka` or `dotenv`:
```bash
pip install -r requirements.txt
```

## Integration with Producer

This consumer is designed to work with [`synthetic_vitals_producer.py`](../producers/synthetic_vitals_producer.py:1):

1. Start the producer:
   ```bash
   cd ../producers
   python synthetic_vitals_producer.py
   ```

2. In another terminal, start the consumer:
   ```bash
   cd ../consumers
   python vitals_consumer.py
   ```

3. Observe real-time vitals data flowing through the system

## Advanced Usage

### Processing Custom Logic

Modify the `process_critical_vitals()` or `process_standard_vitals()` methods to add custom processing:

```python
def process_critical_vitals(self, message):
    """Custom processing logic"""
    # Extract data
    patient_id = message.get('patientId')
    critical_vitals = message.get('criticalVitals', {})
    heart_rate = critical_vitals.get('heartRate', {})
    
    # Custom logic
    if heart_rate.get('status') == 'critical':
        # Trigger alert, send notification, etc.
        self.handle_critical_alert(patient_id, heart_rate)
    
    # Continue with display
    # ... rest of processing
```

### Storing Data

Add database integration to store consumed messages:

```python
def process_message(self, message):
    # Route to appropriate handler
    if 'criticalVitals' in message:
        self.process_critical_vitals(message)
        # Store in database
        self.store_critical_vitals(message)
    elif 'standardVitals' in message:
        self.process_standard_vitals(message)
        # Store in database
        self.store_standard_vitals(message)
```

### Filtering by Patient

Filter messages for specific patients:

```python
def consume(self):
    """Start consuming with patient filter"""
    target_patients = ['MRN123456', 'MRN789012']
    
    while running:
        msg = self.consumer.poll(timeout=1.0)
        # ... error handling ...
        
        message_data = json.loads(msg.value().decode('utf-8'))
        patient_id = message_data.get('patientId')
        
        if patient_id in target_patients:
            self.process_message(message_data)
```

## Related Components

- **Producer**: [`../producers/synthetic_vitals_producer.py`](../producers/synthetic_vitals_producer.py:1)
- **Schemas**: [`../schemas/icu-vitals-*.schema.json`](../schemas/)
- **Configuration**: [`../config/.env`](../config/.env)
- **Flink SQL**: [`../sql/flink/`](../sql/flink/) for stream processing
- **watsonx Agent**: [`../watsonx-agent/`](../watsonx-agent/) for AI-powered clinical decision support
- **Lab 3**: [watsonx Agent Integration](../labs/lab3-watsonx-agent-integration/README.md) for complete setup guide

## Data Flow

### Basic Consumer Flow
```
Producer (synthetic_vitals_producer.py)
    ↓
Kafka Topics
    ├── icu.vitals.critical (every 3s)
    └── icu.vitals.standard (every 30s)
    ↓
Consumer (vitals_consumer.py)
    ↓
Display / Process / Store
```

### AI-Powered Agent Flow
```
Producer → Kafka (icu.vitals.alerts)
    ↓
Agent Consumer (vitals_alert_agent_consumer.py)
    ↓
watsonx Orchestrate Agent (ICU Vitals Alert Analyzer)
    ↓
Enriched Alerts → Kafka (icu.vitals.alerts.enriched)
    ↓
Clinical Decision Support / Notifications
```

See [Lab 3](../labs/lab3-watsonx-agent-integration/README.md) for complete agent integration workflow.

## License

Part of the Confluent Healthcare Demo Project