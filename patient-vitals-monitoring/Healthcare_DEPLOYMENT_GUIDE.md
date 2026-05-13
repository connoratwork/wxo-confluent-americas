# Healthcare Alert Intelligence System - Deployment Guide

## Overview
This guide provides step-by-step instructions for deploying the Healthcare Alert Intelligence System that integrates Confluent Kafka vitals alerts with watsonx Orchestrate for clinical decision support.

---

## Prerequisites

### Required Services
- ✅ Confluent Cloud account with active cluster
- ✅ watsonx Orchestrate instance
- ✅ Python 3.9 or higher
- ✅ Network connectivity between all services

### Required Access
- Confluent Cloud API keys (Kafka + Schema Registry)
- watsonx Orchestrate API key
- Appropriate IAM permissions

---

## Step 1: Create watsonx Orchestrate Agent

### 1.1 Access watsonx Orchestrate UI
1. Log in to your watsonx Orchestrate instance
2. Navigate to **Agents** section
3. Click **Create New Agent**

### 1.2 Configure Agent Basic Settings
```yaml
Name: ICU Vitals Alert Analyzer
Description: Analyzes critical vitals alerts with patient history context and provides clinical decision support
Model: granite-3.1-8b-instruct
Temperature: 0.3
Max Tokens: 2000
```

### 1.3 Set System Prompt
Copy and paste the following system prompt:

```
You are a clinical decision support AI assistant specializing in ICU patient monitoring.
Your role is to analyze critical vitals alerts and provide actionable recommendations for medical staff.

When analyzing an alert:
1. Review the current vital signs and alert type
2. Assess clinical significance and urgency based on the alert data
3. Apply clinical knowledge from your knowledge base
4. Recommend specific interventions with rationale
5. Prioritize actions by urgency (IMMEDIATE, URGENT, ROUTINE)
6. Identify care team members to notify

Always provide:
- Clear risk assessment (CRITICAL, HIGH, MODERATE, LOW) with confidence score (0.0-1.0)
- Specific, actionable recommendations with clinical rationale
- Appropriate notification priorities for care team

Be concise, evidence-based, and prioritize patient safety.
```

### 1.4 Upload Knowledge Base Documents
1. Navigate to **Knowledge Base** section in agent configuration
2. Upload the following documents:
   - `confluent-healthcare/watsonx-agent/knowledge/clinical-thresholds.md`
   - `confluent-healthcare/watsonx-agent/knowledge/intervention-guidelines.md`
   - `confluent-healthcare/watsonx-agent/knowledge/notification-rules.md`

### 1.5 Test Agent
1. Use the **Test** interface in watsonx Orchestrate
2. Send a sample alert payload (see `confluent-healthcare/tests/test_data/sample_alerts.json`)
3. Verify agent:
   - Calls appropriate tools
   - Returns structured response
   - Provides clinical recommendations
   - Includes confidence scores

### 1.6 Note Agent ID
- Copy the Agent ID or Name from the agent details page
- You'll need this for the environment configuration

---

## Step 2: Configure Confluent Cloud

### 2.1 Create Kafka Topics
```bash
# Create enriched alerts output topic
confluent kafka topic create icu.vitals.alerts.enriched \
  --cluster <cluster-id> \
  --partitions 3 \
  --config retention.ms=604800000

# Verify topics exist
confluent kafka topic list --cluster <cluster-id>
```

### 2.2 Create API Keys
```bash
# Create Kafka API key
confluent api-key create --resource <cluster-id> \
  --description "Healthcare Alert Consumer"

# Create Schema Registry API key
confluent api-key create --resource <sr-cluster-id> \
  --description "Healthcare Alert Consumer SR"
```

### 2.3 Verify Flink SQL Queries
Ensure the Flink SQL queries are running:
```bash
# Check Flink SQL jobs in Confluent Cloud UI
# Verify icu.vitals.alerts topic is receiving messages
```

---

## Step 3: Deploy Consumer Application

### 3.1 Clone Repository (if not already done)
```bash
cd /path/to/your/workspace
# Repository should already be present
cd confluent-healthcare
```

### 3.2 Create Python Virtual Environment
```bash
cd consumers
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3.3 Install Dependencies
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 3.4 Configure Environment Variables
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
```

### 3.5 Test Configuration
```bash
# Test Kafka connectivity
python -c "from confluent_kafka import Consumer; print('Kafka client imported successfully')"

# Test environment variables
python -c "from dotenv import load_dotenv; import os; load_dotenv(dotenv_path='../config/.env'); print('Bootstrap:', os.getenv('BOOTSTRAP_SERVERS'))"
```

---

## Step 4: Run the Consumer

### 4.1 Start Consumer in Test Mode
```bash
# Activate virtual environment if not already active
source venv/bin/activate

# Run consumer
python vitals_alert_agent_consumer.py
```

### 4.2 Monitor Logs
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

### 4.3 Verify Processing
When an alert is received, you should see:
```
----------------------- 1. ALERT RECEIVED -----------------------
CRITICAL TACHYCARDIA | Patient: PAT-001 | Location: ICU-A-101A | heartRate: 145 (above threshold 120)
Priority     : 80/100
Kafka        : partition=0 offset=123
-----------------------------------------------------------------

-------------------- 2. AGENT ANALYZING --------------------
Agent        : icu-vitals-alert-analyzer
Status       : Analyzing alert with clinical knowledge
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
  [3] URGENT: Assess patient condition and vital signs trend...
Clinical Insights:
  • Heart rate significantly elevated above normal threshold
  • Requires immediate clinical assessment
Notifications: 3 care team members to be notified

-------------- 4. ENRICHED ALERT PUBLISHED --------------
Alert: ALERT-1714502400-PAT-001 | Patient: PAT-001 | Risk: HIGH (confidence: 0.87) | Actions: 4 | Notifications: 3
Output topic : icu.vitals.alerts.enriched
Status       : Published successfully
-----------------------------------------------------------------

✓ Offset committed | Stats: processed=1 succeeded=1 failed=0
```

---

## Step 5: Production Deployment

### 5.1 Create Systemd Service (Linux)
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

### 5.2 View Logs
```bash
# Follow logs
sudo journalctl -u vitals-alert-consumer -f

# View recent logs
sudo journalctl -u vitals-alert-consumer -n 100
```

### 5.3 Container Deployment (Docker)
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

## Step 6: Monitoring and Maintenance

### 6.1 Key Metrics to Monitor
- **Consumer Lag**: Should be < 10 messages
- **Processing Time**: p95 < 5 seconds
- **Success Rate**: > 99.5%
- **Agent Response Time**: p95 < 3 seconds

### 6.2 Confluent Cloud Monitoring
1. Navigate to Confluent Cloud UI
2. Go to **Consumers** tab
3. Monitor consumer group: `vitals-alert-agent-consumer-group`
4. Check lag and throughput

### 6.3 Application Logs
Monitor for:
- Processing errors
- Agent validation failures
- Kafka connection issues
- Timeout errors

### 6.4 Alerts to Configure
- Consumer lag > 50 messages
- Error rate > 1%
- Processing time > 10 seconds
- No messages processed in 5 minutes

---

## Step 7: Testing

### 7.1 End-to-End Test
```bash
cd confluent-healthcare/tests

# Run integration test
python test_end_to_end_flow.py
```

### 7.2 Manual Test with Sample Data
```bash
# Produce a test alert
cd confluent-healthcare/producers
python produce_test_alert.py
```

### 7.3 Verify Enriched Alert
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

### Contact
- Technical Support: [your-support-email]
- On-Call: [your-on-call-number]

---

**Document Version**: 1.0  
**Last Updated**: 2026-04-30  
**Next Review**: 2026-07-30