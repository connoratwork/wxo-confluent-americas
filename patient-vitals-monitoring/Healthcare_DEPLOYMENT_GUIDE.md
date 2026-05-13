# Healthcare Alert Intelligence System - Deployment Guide

## Overview
This guide provides step-by-step instructions for deploying the Healthcare Alert Intelligence System that integrates Confluent Kafka vitals alerts with watsonx Orchestrate for clinical decision support.

---

## Prerequisites

### Required Services
- ✅ Confluent Cloud account with active cluster
- ✅ watsonx Orchestrate instance
- ✅ watsonx.data instance with Iceberg catalog
- ✅ Python 3.9 or higher
- ✅ Network connectivity between all services

### Required Access
- Confluent Cloud API keys (Kafka + Schema Registry)
- watsonx Orchestrate API key
- watsonx.data credentials
- Appropriate IAM permissions

---

## Step 1: Set Up watsonx.data Tables

### 1.1 Connect to watsonx.data
```bash
# Use your preferred SQL client or watsonx.data UI
# Connection details from your watsonx.data instance
```

### 1.2 Create Iceberg Tables
Execute the SQL scripts in order:

```bash
cd confluent-healthcare/sql/iceberg

# Execute in order:
# 1. Patient demographics
psql -h <watsonx-data-host> -U <username> -d ehr -f 01_patient_demographics.sql

# 2. Encounters
psql -h <watsonx-data-host> -U <username> -d ehr -f 02_encounters.sql

# 3. Additional tables (medications, diagnoses, procedures)
psql -h <watsonx-data-host> -U <username> -d ehr -f 03_04_05_remaining_tables.sql

# 4. Vital signs history
psql -h <watsonx-data-host> -U <username> -d ehr -f 06_vital_signs_history.sql
```

### 1.3 Verify Tables
```sql
-- Check tables exist
SHOW TABLES IN ehr;

-- Verify structure
DESCRIBE ehr.patient_demographics;
DESCRIBE ehr.vital_signs_history;
```

### 1.4 Load Sample Data (Optional)
```sql
-- Insert sample patient data for testing
-- See SQL files for example INSERT statements
```

---

## Step 2: Create watsonx Orchestrate Agent

### 2.1 Access watsonx Orchestrate UI
1. Log in to your watsonx Orchestrate instance
2. Navigate to **Agents** section
3. Click **Create New Agent**

### 2.2 Configure Agent Basic Settings
```yaml
Name: ICU Vitals Alert Analyzer
Description: Analyzes critical vitals alerts with patient history context and provides clinical decision support
Model: granite-3.1-8b-instruct
Temperature: 0.3
Max Tokens: 2000
```

### 2.3 Set System Prompt
Copy and paste the following system prompt:

```
You are a clinical decision support AI assistant specializing in ICU patient monitoring. 
Your role is to analyze critical vitals alerts in the context of patient medical history 
and provide actionable recommendations for medical staff.

When analyzing an alert:
1. Review the current vital signs and alert type
2. Compare against patient's historical baseline using the query_vital_signs_baseline tool
3. Consider active medications using the query_active_medications tool
4. Consider diagnoses using the query_diagnoses_history tool
5. Assess clinical significance and urgency
6. Recommend specific interventions with rationale
7. Prioritize actions by urgency (IMMEDIATE, URGENT, ROUTINE)
8. Identify care team members to notify

Always provide:
- Clear risk assessment (CRITICAL, HIGH, MODERATE, LOW) with confidence score (0.0-1.0)
- Specific, actionable recommendations with clinical rationale
- Baseline comparison showing deviation from patient's normal
- Appropriate notification priorities for care team

Be concise, evidence-based, and prioritize patient safety. Use the available tools to query patient data from watsonx.data.
```

### 2.4 Configure Agent Tools

#### Tool 1: query_patient_demographics
```yaml
Name: query_patient_demographics
Description: Retrieve patient demographic information and emergency contacts
Type: SQL Query
Connection: watsonx.data
Database: ehr
Query: |
  SELECT 
    patient_id,
    mrn,
    first_name,
    last_name,
    age,
    gender,
    primary_care_physician,
    emergency_contact_name,
    emergency_contact_phone,
    emergency_contact_relationship
  FROM ehr.patient_demographics
  WHERE mrn = {{mrn}}
Parameters:
  - name: mrn
    type: string
    required: true
    description: Medical Record Number
```

#### Tool 2: query_vital_signs_baseline
```yaml
Name: query_vital_signs_baseline
Description: Calculate patient's vital signs baseline from last 7 days of normal readings
Type: SQL Query
Connection: watsonx.data
Database: ehr
Query: |
  SELECT 
    vital_type,
    AVG(value) as avg_value,
    MIN(value) as min_value,
    MAX(value) as max_value,
    STDDEV(value) as stddev_value,
    COUNT(*) as measurement_count,
    unit
  FROM ehr.vital_signs_history
  WHERE patient_id = {{patient_id}}
    AND measurement_date >= CURRENT_TIMESTAMP - INTERVAL 7 DAYS
    AND status = 'normal'
  GROUP BY vital_type, unit
  ORDER BY vital_type
Parameters:
  - name: patient_id
    type: string
    required: true
    description: Internal patient identifier
```

#### Tool 3: query_recent_encounters
```yaml
Name: query_recent_encounters
Description: Get current and recent encounter information
Type: SQL Query
Connection: watsonx.data
Database: ehr
Query: |
  SELECT 
    encounter_id,
    admission_date,
    discharge_date,
    encounter_type,
    primary_diagnosis_code,
    primary_diagnosis_description,
    attending_physician,
    location_unit,
    location_room
  FROM ehr.encounters
  WHERE patient_id = {{patient_id}}
    AND (discharge_date IS NULL OR discharge_date >= CURRENT_TIMESTAMP - INTERVAL 30 DAYS)
  ORDER BY admission_date DESC
  LIMIT 5
Parameters:
  - name: patient_id
    type: string
    required: true
```

#### Tool 4: query_active_medications
```yaml
Name: query_active_medications
Description: Retrieve current medications that may affect vital signs
Type: SQL Query
Connection: watsonx.data
Database: ehr
Query: |
  SELECT 
    medication_name,
    dosage,
    route,
    frequency,
    start_date,
    prescribing_physician,
    indication
  FROM ehr.medications
  WHERE patient_id = {{patient_id}}
    AND start_date <= CURRENT_TIMESTAMP
    AND (end_date IS NULL OR end_date >= CURRENT_TIMESTAMP)
    AND status = 'active'
  ORDER BY start_date DESC
Parameters:
  - name: patient_id
    type: string
    required: true
```

#### Tool 5: query_diagnoses_history
```yaml
Name: query_diagnoses_history
Description: Get relevant diagnoses that provide clinical context
Type: SQL Query
Connection: watsonx.data
Database: ehr
Query: |
  SELECT 
    diagnosis_code,
    diagnosis_description,
    diagnosis_type,
    diagnosis_date,
    status,
    diagnosing_physician
  FROM ehr.diagnoses
  WHERE patient_id = {{patient_id}}
    AND status = 'active'
  ORDER BY diagnosis_date DESC
  LIMIT 10
Parameters:
  - name: patient_id
    type: string
    required: true
```

### 2.5 Upload Knowledge Base Documents
1. Navigate to **Knowledge Base** section in agent configuration
2. Upload the following documents:
   - `confluent-healthcare/watsonx-agent/knowledge/clinical-thresholds.md`
   - `confluent-healthcare/watsonx-agent/knowledge/intervention-guidelines.md`
   - `confluent-healthcare/watsonx-agent/knowledge/notification-rules.md`

### 2.6 Test Agent
1. Use the **Test** interface in watsonx Orchestrate
2. Send a sample alert payload (see `confluent-healthcare/tests/test_data/sample_alerts.json`)
3. Verify agent:
   - Calls appropriate tools
   - Returns structured response
   - Provides clinical recommendations
   - Includes confidence scores

### 2.7 Note Agent ID
- Copy the Agent ID or Name from the agent details page
- You'll need this for the environment configuration

---

## Step 3: Configure Confluent Cloud

### 3.1 Create Kafka Topics
```bash
# Create enriched alerts output topic
confluent kafka topic create icu.vitals.alerts.enriched \
  --cluster <cluster-id> \
  --partitions 3 \
  --config retention.ms=604800000

# Verify topics exist
confluent kafka topic list --cluster <cluster-id>
```

### 3.2 Create API Keys
```bash
# Create Kafka API key
confluent api-key create --resource <cluster-id> \
  --description "Healthcare Alert Consumer"

# Create Schema Registry API key
confluent api-key create --resource <sr-cluster-id> \
  --description "Healthcare Alert Consumer SR"
```

### 3.3 Verify Flink SQL Queries
Ensure the Flink SQL queries are running:
```bash
# Check Flink SQL jobs in Confluent Cloud UI
# Verify icu.vitals.alerts topic is receiving messages
```

---

## Step 4: Deploy Consumer Application

### 4.1 Clone Repository (if not already done)
```bash
cd /path/to/your/workspace
# Repository should already be present
cd confluent-healthcare
```

### 4.2 Create Python Virtual Environment
```bash
cd consumers
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 4.3 Install Dependencies
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 4.4 Configure Environment Variables
```bash
# Copy example environment file
cp ../config/.env.example ../config/.env

# Edit .env file with your credentials
nano ../config/.env  # or use your preferred editor
```

Fill in the following values:
```bash
# Confluent Kafka
BOOTSTRAP_SERVERS=pkc-xxxxx.us-east-1.aws.confluent.cloud:9092
SASL_USERNAME=<your-kafka-api-key>
SASL_PASSWORD=<your-kafka-api-secret>

# Schema Registry
SCHEMA_REGISTRY_URL=https://psrc-xxxxx.us-east-1.aws.confluent.cloud
SCHEMA_REGISTRY_API_KEY=<your-sr-key>
SCHEMA_REGISTRY_API_SECRET=<your-sr-secret>

# Topics
ALERTS_INPUT_TOPIC=icu.vitals.alerts
ALERTS_OUTPUT_TOPIC=icu.vitals.alerts.enriched

# Consumer
ALERT_CONSUMER_GROUP_ID=vitals-alert-agent-consumer-group

# watsonx Orchestrate
WXO_INSTANCE_URL=https://your-instance.watsonx.cloud
WXO_AUTH_URL=https://iam.cloud.ibm.com/identity/token
WXO_API_KEY=<your-watsonx-api-key>
WXO_AGENT_ID_OR_NAME=<your-agent-id-or-name>
WXO_TIMEOUT_SECONDS=60

# watsonx.data (for reference - used by agent tools)
WATSONX_DATA_HOST=your-watsonx-data-host.cloud.ibm.com
WATSONX_DATA_DATABASE=ehr
```

### 4.5 Test Configuration
```bash
# Test Kafka connectivity
python -c "from confluent_kafka import Consumer; print('Kafka client imported successfully')"

# Test environment variables
python -c "from dotenv import load_dotenv; import os; load_dotenv(dotenv_path='../config/.env'); print('Bootstrap:', os.getenv('BOOTSTRAP_SERVERS'))"
```

---

## Step 5: Run the Consumer

### 5.1 Start Consumer in Test Mode
```bash
# Activate virtual environment if not already active
source venv/bin/activate

# Run consumer
python vitals_alert_agent_consumer.py
```

### 5.2 Monitor Logs
You should see output like:
```
================== VITALS ALERT AGENT CONSUMER ==================
Input topic  : icu.vitals.alerts
Output topic : icu.vitals.alerts.enriched
Agent        : icu-vitals-alert-analyzer
=================================================================

[INFO] Subscribed to topic: icu.vitals.alerts
[INFO] Consumer group: vitals-alert-agent-consumer-group
[INFO] Waiting for messages...
```

### 5.3 Verify Processing
When an alert is received, you should see:
```
----------------------- 1. ALERT RECEIVED -----------------------
CRITICAL TACHYCARDIA | Patient: PAT-001 | Location: ICU-A-101A | heartRate: 145 (above threshold 120)
Priority     : 80/100
Kafka        : partition=0 offset=123
-----------------------------------------------------------------

-------------------- 2. AGENT ANALYZING --------------------
Agent        : icu-vitals-alert-analyzer
Status       : Analyzing alert with patient history from watsonx.data
-----------------------------------------------------------------

--------------------- 3. DECISION READY ---------------------
Status       : Agent response received and validated
Processing   : 2.34 seconds
-----------------------------------------------------------------
Risk Level   : HIGH
Confidence   : 0.87
Recommended Actions:
  [1] IMMEDIATE: Obtain 12-lead ECG immediately to rule out atrial fibrillation...
  [2] IMMEDIATE: Check beta-blocker administration compliance...
  [3] URGENT: Assess for sepsis criteria given pneumonia diagnosis...
Clinical Insights:
  • Heart rate 93% above patient's 7-day baseline average
  • Sustained tachycardia despite beta-blocker therapy
Notifications: 3 care team members to be notified

-------------- 4. ENRICHED ALERT PUBLISHED --------------
Alert: ALERT-1714502400-PAT-001 | Patient: PAT-001 | Risk: HIGH (confidence: 0.87) | Actions: 4 | Notifications: 3
Output topic : icu.vitals.alerts.enriched
Status       : Published successfully
-----------------------------------------------------------------

✓ Offset committed | Stats: processed=1 succeeded=1 failed=0
```

---

## Step 6: Production Deployment

### 6.1 Create Systemd Service (Linux)
```bash
sudo nano /etc/systemd/system/vitals-alert-consumer.service
```

Add the following content:
```ini
[Unit]
Description=Healthcare Vitals Alert Agent Consumer
After=network.target

[Service]
Type=simple
User=<your-user>
WorkingDirectory=/path/to/confluent-healthcare/consumers
Environment="PATH=/path/to/confluent-healthcare/consumers/venv/bin"
ExecStart=/path/to/confluent-healthcare/consumers/venv/bin/python vitals_alert_agent_consumer.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start the service:
```bash
sudo systemctl daemon-reload
sudo systemctl enable vitals-alert-consumer
sudo systemctl start vitals-alert-consumer
sudo systemctl status vitals-alert-consumer
```

### 6.2 View Logs
```bash
# Follow logs
sudo journalctl -u vitals-alert-consumer -f

# View recent logs
sudo journalctl -u vitals-alert-consumer -n 100
```

### 6.3 Container Deployment (Docker)
Create `Dockerfile`:
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY consumers/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY consumers/*.py ./
COPY config/.env ./config/
COPY schemas/ ./schemas/

CMD ["python", "vitals_alert_agent_consumer.py"]
```

Build and run:
```bash
docker build -t vitals-alert-consumer .
docker run -d --name vitals-alert-consumer \
  --restart unless-stopped \
  vitals-alert-consumer
```

---

## Step 7: Monitoring and Maintenance

### 7.1 Key Metrics to Monitor
- **Consumer Lag**: Should be < 10 messages
- **Processing Time**: p95 < 5 seconds
- **Success Rate**: > 99.5%
- **Agent Response Time**: p95 < 3 seconds

### 7.2 Confluent Cloud Monitoring
1. Navigate to Confluent Cloud UI
2. Go to **Consumers** tab
3. Monitor consumer group: `vitals-alert-agent-consumer-group`
4. Check lag and throughput

### 7.3 Application Logs
Monitor for:
- Processing errors
- Agent validation failures
- Kafka connection issues
- Timeout errors

### 7.4 Alerts to Configure
- Consumer lag > 50 messages
- Error rate > 1%
- Processing time > 10 seconds
- No messages processed in 5 minutes

---

## Step 8: Testing

### 8.1 End-to-End Test
```bash
cd confluent-healthcare/tests

# Run integration test
python test_end_to_end_flow.py
```

### 8.2 Manual Test with Sample Data
```bash
# Produce a test alert
cd confluent-healthcare/producers
python produce_test_alert.py
```

### 8.3 Verify Enriched Alert
```bash
# Consume from enriched alerts topic
confluent kafka topic consume icu.vitals.alerts.enriched \
  --cluster <cluster-id> \
  --from-beginning
```

---

## Troubleshooting

### Issue: Consumer not receiving messages
**Check**:
- Kafka credentials are correct
- Topic name is correct
- Consumer group has permissions
- Flink SQL is producing alerts

### Issue: Agent call fails
**Check**:
- watsonx Orchestrate API key is valid
- Agent ID/name is correct
- Network connectivity to watsonx
- Agent is properly configured with tools

### Issue: Agent response validation fails
**Check**:
- Agent system prompt is correct
- Agent is returning structured JSON
- Response includes required fields
- Check agent logs in watsonx Orchestrate

### Issue: watsonx.data queries fail
**Check**:
- watsonx.data credentials in agent tools
- Tables exist and have data
- Network connectivity
- SQL syntax is correct

---

## Security Considerations

### Credentials Management
- ✅ Never commit `.env` file to git
- ✅ Use secrets management (AWS Secrets Manager, HashiCorp Vault)
- ✅ Rotate API keys regularly
- ✅ Use least-privilege access

### Network Security
- ✅ Use TLS/SSL for all connections
- ✅ Restrict network access with security groups
- ✅ Use VPC peering if available
- ✅ Enable audit logging

### HIPAA Compliance
- ✅ Encrypt data at rest and in transit
- ✅ Implement access controls
- ✅ Enable audit logging
- ✅ Regular security assessments
- ✅ Business Associate Agreements (BAA) with vendors

---

## Maintenance Tasks

### Daily
- Monitor consumer lag
- Check error logs
- Verify processing metrics

### Weekly
- Review agent performance
- Check for failed messages
- Analyze response times

### Monthly
- Review and update knowledge base
- Optimize agent prompts
- Update clinical thresholds
- Review notification rules

### Quarterly
- Update dependencies
- Security patches
- Performance optimization
- Clinical guideline updates

---

## Support and Resources

### Documentation
- [Confluent Cloud Docs](https://docs.confluent.io/)
- [watsonx Orchestrate Docs](https://www.ibm.com/docs/en/watsonx/watson-orchestrate)
- [watsonx.data Docs](https://www.ibm.com/docs/en/watsonxdata)

### Contact
- Technical Support: [your-support-email]
- On-Call: [your-on-call-number]

---

**Document Version**: 1.0  
**Last Updated**: 2026-04-30  
**Next Review**: 2026-07-30