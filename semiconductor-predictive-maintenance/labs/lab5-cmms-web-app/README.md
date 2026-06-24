# Lab 5: CMMS Web Application

## Objective

Deploy and demonstrate the technician-facing CMMS web application that displays AI-enriched maintenance alerts and provides an interactive Q&A copilot.

**Duration:** 30-45 minutes

## Prerequisites

- Completed Labs 1-4
- Agent responses flowing to `fab.maintenance.agent.responses`
- Python 3.11 virtual environment

## Architecture Context

```
fab.maintenance.agent.responses → Notification Service → SQLite Database
                                                              ↓
                                                         Flask Web App
                                                              ↓
                                                    Technician Interface
```

---

## Step 1: Set Up the Demo Portal

### 1.1 Navigate to Demo Portal Directory

```bash
cd semiconductor-predictive-maintenance/demo-portal
```

### 1.2 Create Python 3.11 Virtual Environment

```bash
python3.11 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

### 1.3 Configure Environment Variables

```bash
cp .env.example .env
```

Edit `.env` and add:

```bash
# Kafka Configuration (same as consumer-app)
KAFKA_BOOTSTRAP_SERVERS=your-bootstrap-server
KAFKA_API_KEY=your-kafka-api-key
KAFKA_API_SECRET=your-kafka-api-secret

# watsonx Orchestrate (for technician Q&A copilot)
WXO_INSTANCE_URL=your-wxo-instance-url
WXO_API_KEY=your-wxo-api-key
WXO_INSTANCE_CLOUD=ibmcloud
WXO_TECHNICIAN_AGENT_ID_OR_NAME=your-technician-copilot-agent-uuid
WXO_UI_AGENT_URL=https://us-south.watson-orchestrate.cloud.ibm.com/chat
```

---

## Step 2: Seed Sample Data (Optional)

### 2.1 Create Initial Issue Records

```bash
python -m shared.sample_data
```

This creates sample issue records for demo purposes.

---

## Step 3: Start the Notification Consumer

### 3.1 Open Terminal 1

```bash
cd semiconductor-predictive-maintenance/demo-portal
source venv/bin/activate
python -m notification-service.consumer
```

**Expected output:**
```
Demo portal notification consumer started
Listening on topic: fab.maintenance.agent.responses
```

This service:
- Consumes enriched responses from Kafka
- Creates issue records in SQLite
- Generates simulated SMS notifications

---

## Step 4: Start the Flask Web Application

### 4.1 Open Terminal 2

```bash
cd semiconductor-predictive-maintenance/demo-portal
source venv/bin/activate
python -m webapp.app
```

**Expected output:**
```
 * Running on http://127.0.0.1:5001
```

### 4.2 Open the Web App

Navigate to: `http://localhost:5001`

You should see the CMMS work queue dashboard.

---

## Step 5: Generate Live Alerts

### 5.1 Open Terminal 3

```bash
cd semiconductor-predictive-maintenance/consumer-app
source venv/bin/activate
python consume_maintenance_alerts_with_agent.py
```

### 5.2 Open Terminal 4

```bash
cd semiconductor-predictive-maintenance/consumer-app
source venv/bin/activate
python produce_equipment_events.py --csv-file ../setup/data/test_equipment_anomalies.csv
```

### 5.3 Watch the Flow

- Terminal 4: Events produced
- Terminal 3: Agent responses generated
- Terminal 1: Issue records created
- Browser: New records appear in work queue

---

## Step 6: Demo the iPhone SMS Experience

### 6.1 Open the Phone-Only View

```bash
open -na "Google Chrome" --args --app="http://localhost:5001/sms/phone"
```

This opens a standalone iPhone simulation showing SMS notifications.

### 6.2 Replay Events

Run the producer again to see notifications arrive in real time on the phone screen.

### 6.3 Click a Notification

Clicking opens the full issue detail page in a new tab.

---

## Step 7: Demo the Technician Q&A Copilot

### 7.1 Open an Issue Record

From the work queue, click any issue record.

### 7.2 Ask a Question

In the "Technician Q&A Agent" panel, type:

```
What are the recommended inspection steps for this pump?
```

### 7.3 Verify Response Source

The response should show:
```
Answered by: watsonx Orchestrate Technician Copilot
```

---

## Step 8: Client Demo Flow

### 8.1 Recommended Demo Sequence

1. **Show the phone first** (standalone window)
   - Explain: "Technicians receive SMS alerts in real time"
   - Replay events to show live notifications arriving

2. **Click a notification**
   - Opens full CMMS issue record
   - Show AI-generated maintenance analysis
   - Show recommended actions

3. **Demo the Q&A copilot**
   - Ask contextual questions
   - Show instant AI-powered answers
   - Highlight "Continue in watsonx Orchestrate" link

4. **Show the work queue**
   - Multiple issues prioritized by urgency
   - Real-time updates as new anomalies occur

### 8.2 Key Talking Points

- **Proactive alerting**: Technicians notified before failures occur
- **AI-powered triage**: Agent analyzes context and recommends actions
- **Reduced downtime**: Shift from reactive to predictive maintenance
- **Technician empowerment**: Instant access to knowledge and guidance

---

## Validation Checklist

- [ ] Demo portal virtual environment created
- [ ] `.env` configured with Kafka and WXO credentials
- [ ] Notification consumer running
- [ ] Flask web app running on port 5001
- [ ] Work queue displays issue records
- [ ] Phone-only view opens in Chrome app mode
- [ ] Notifications arrive in real time
- [ ] Technician Q&A copilot responds correctly
- [ ] Response source indicator shows WXO

---

## Troubleshooting

### Port 5001 Already in Use

**Error:** `Address already in use`

**Solution:**
```bash
lsof -ti:5001 | xargs kill -9
```

Then restart Flask.

---

### Notification Consumer Not Creating Records

**Symptom:** No new records appear in work queue

**Solution:**
- Verify Terminal 1 (notification consumer) is running
- Check Terminal 1 logs for errors
- Verify Kafka credentials in `demo-portal/.env`
- Ensure `fab.maintenance.agent.responses` has messages

---

### Technician Q&A Shows Fallback

**Symptom:** "Answered by: Local fallback assistant"

**Solution:**
- Verify `WXO_TECHNICIAN_AGENT_ID_OR_NAME` in `.env`
- Check Terminal 3 (Flask) logs for WXO errors
- Ensure technician copilot agent exists in WXO
- Verify WXO API key is valid

---

## Next Steps

Congratulations! You've completed the full semiconductor predictive maintenance demo.

**You can now:**
- Present this demo to clients
- Customize the knowledge base for specific use cases
- Extend the CMMS UI with additional features
- Integrate with real equipment data sources

---

## Additional Resources

- [Flask Documentation](https://flask.palletsprojects.com/)
- [SQLite Python Tutorial](https://docs.python.org/3/library/sqlite3.html)
- [Maximo Integration Patterns](https://www.ibm.com/docs/en/mam)
- [Demo Best Practices](../CLIENT_DEMO_SCRIPT.md)
