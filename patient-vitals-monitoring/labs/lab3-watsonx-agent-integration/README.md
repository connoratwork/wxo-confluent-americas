# Lab 3: watsonx Orchestrate Agent Integration

**Duration:** 60-90 minutes  
**Difficulty:** Advanced

## 🎯 What You'll Build

By the end of this lab, you will have a **complete AI-powered clinical decision support system** that:

- enriches critical vitals alerts with patient medical history
- provides evidence-based clinical recommendations
- compares current vitals against patient-specific baselines
- generates prioritized care team notifications
- assesses risk levels with confidence scores

## 🎓 Learning Objectives

You will learn how to:

1. Set up watsonx.data tables for patient medical records
2. Create and configure a watsonx Orchestrate agent
3. Connect the agent to watsonx.data query tools
4. Upload clinical knowledge base documents
5. Deploy the enriched alert consumer pipeline
6. Test and validate agent responses
7. Monitor the complete end-to-end workflow

## 📋 Prerequisites

- ✅ Completed [Lab 1: Complete Confluent Cloud Setup for ICU Vitals Monitoring](../lab1-confluent-setup/README.md)
- ✅ Completed [Lab 2: Testing ICU Vitals Scenarios](../lab2-testing-vitals-scenarios/README.md)
- ✅ watsonx Orchestrate instance access
- ✅ watsonx.data instance access
- ✅ Python 3.9+ installed locally
- ✅ Alerts flowing in `icu.vitals.alerts` topic

## 🏗️ What You're Building

```text
┌───────────────────────────────────────────────────────────────────────┐
│                    AI-Enhanced Alert Pipeline                         │
│                                                                       │
│  1. Kafka Alert Topic                                                 │
│     └─> icu.vitals.alerts                                             │
│         └─> Critical vitals alerts from Flink                         │
│                                                                       │
│  2. Python Consumer                                                   │
│     └─> vitals_alert_agent_consumer.py                                │
│         ├─> Reads alerts from Kafka                                   │
│         ├─> Builds agent request payload                              │
│         └─> Calls watsonx Orchestrate agent                           │
│                                                                       │
│  3. watsonx Orchestrate Agent                                         │
│     └─> ICU Vitals Alert Analyzer                                     │
│         ├─> Queries patient demographics                              │
│         ├─> Retrieves vital signs baseline                            │
│         ├─> Checks recent encounters                                  │
│         ├─> Reviews active medications                                │
│         ├─> Analyzes diagnoses history                                │
│         └─> Applies clinical knowledge base                           │
│                                                                       │
│  4. watsonx.data                                                      │
│     └─> Iceberg tables with patient medical records                   │
│         ├─> patient_demographics                                      │
│         ├─> vital_signs_history                                       │
│         ├─> encounters                                                │
│         ├─> medications                                               │
│         └─> diagnoses                                                 │
│                                                                       │
│  5. Enriched Alert Output                                             │
│     └─> icu.vitals.alerts.enriched                                    │
│         └─> AI-enhanced alerts with recommendations                   │
└───────────────────────────────────────────────────────────────────────┘
```

## 🎬 Why This Matters

This lab demonstrates how to augment real-time streaming alerts with AI-powered clinical intelligence:

- **Context-aware decisions**: Agent considers patient history, not just current vitals
- **Personalized baselines**: Compares against patient-specific norms, not population averages
- **Medication awareness**: Identifies drug-related causes of abnormal vitals
- **Evidence-based recommendations**: Provides specific, actionable clinical guidance
- **Intelligent routing**: Determines appropriate care team notifications

---

## 📝 Lab Steps

### Part 1: Set Up watsonx.data Tables

#### Step 1.1: Access watsonx.data

1. Log in to your watsonx.data instance
2. Navigate to the SQL workspace
3. Verify you have access to create tables

✅ **Checkpoint:** You can access the watsonx.data SQL interface.

---

#### Step 1.2: Create Healthcare Database Schema

Execute the SQL scripts from [`../../sql/iceberg/`](../../sql/iceberg/) in order:

**1. Patient Demographics Table**

Open [`../../sql/iceberg/01_patient_demographics.sql`](../../sql/iceberg/01_patient_demographics.sql) and execute:

```sql
-- Creates table for patient demographic information
-- Includes: MRN, name, age, gender, physicians, emergency contacts
```

**2. Encounters Table**

Open [`../../sql/iceberg/02_encounters.sql`](../../sql/iceberg/02_encounters.sql) and execute:

```sql
-- Creates table for patient encounters (admissions, visits)
-- Includes: admission dates, diagnoses, locations, physicians
```

**3. Medications, Diagnoses, and Procedures Tables**

Open [`../../sql/iceberg/03_04_05_remaining_tables.sql`](../../sql/iceberg/03_04_05_remaining_tables.sql) and execute:

```sql
-- Creates tables for:
-- - Active medications
-- - Diagnoses history
-- - Procedures performed
```

**4. Vital Signs History Table**

Open [`../../sql/iceberg/06_vital_signs_history.sql`](../../sql/iceberg/06_vital_signs_history.sql) and execute:

```sql
-- Creates table for historical vital signs
-- Used to calculate patient-specific baselines
```

✅ **Checkpoint:** All 5 tables are created in watsonx.data.

---

#### Step 1.3: Verify Tables

```sql
-- List all tables
SHOW TABLES IN iceberg_data.healthcare;

-- Verify structure
DESCRIBE iceberg_data.healthcare.patient_demographics;
DESCRIBE iceberg_data.healthcare.vital_signs_history;
DESCRIBE iceberg_data.healthcare.encounters;
DESCRIBE iceberg_data.healthcare.medications;
DESCRIBE iceberg_data.healthcare.diagnoses;
```

✅ **Checkpoint:** All tables exist with correct schemas.

---

#### Step 1.4: Load Sample Patient Data

The SQL files include sample INSERT statements. Execute them to populate test data:

```sql
-- Insert sample patients
-- See individual SQL files for example data
```

Verify data:

```sql
SELECT COUNT(*) FROM iceberg_data.healthcare.patient_demographics;
SELECT * FROM iceberg_data.healthcare.patient_demographics LIMIT 5;
```

✅ **Checkpoint:** Sample patient data is loaded.

---

### Part 2: Create watsonx Orchestrate Agent

Reference: [`../../watsonx-agent/README.md`](../../watsonx-agent/README.md)

#### Step 2.1: Create New Agent

1. Log in to watsonx Orchestrate
2. Navigate to **Agents**
3. Click **Create New Agent**
4. Configure basic settings:

```yaml
Name: ICU Vitals Alert Analyzer
Description: Analyzes critical vitals alerts with patient history context and provides clinical decision support
Model: granite-3.1-8b-instruct
Temperature: 0.3
Max Tokens: 2000
```

✅ **Checkpoint:** Agent is created with basic configuration.

---

#### Step 2.2: Configure System Prompt

In the agent configuration, set the system prompt:

```
You are a clinical decision support AI assistant specializing in ICU patient monitoring. 
Your role is to analyze critical vitals alerts in the context of patient medical history 
and provide actionable recommendations for medical staff.

When analyzing an alert:
1. Review the current vital signs and alert type
2. Query patient demographics using query_patient_demographics tool
3. Compare against patient's historical baseline using query_vital_signs_baseline tool
4. Consider active medications using query_active_medications tool
5. Consider diagnoses using query_diagnoses_history tool
6. Review recent encounters using query_recent_encounters tool
7. Assess clinical significance and urgency
8. Recommend specific interventions with rationale
9. Prioritize actions by urgency (IMMEDIATE, URGENT, ROUTINE)
10. Identify care team members to notify

Always provide:
- Clear risk assessment (CRITICAL, HIGH, MODERATE, LOW) with confidence score (0.0-1.0)
- Specific, actionable recommendations with clinical rationale
- Baseline comparison showing deviation from patient's normal
- Appropriate notification priorities for care team

Be concise, evidence-based, and prioritize patient safety. Use the available tools to query patient data from watsonx.data.

Output your response as valid JSON matching this structure:
{
  "agentDecision": {
    "riskLevel": "CRITICAL|HIGH|MODERATE|LOW",
    "confidenceScore": 0.0-1.0,
    "recommendedActions": [
      {
        "priority": 1,
        "action": "specific action",
        "rationale": "clinical reasoning",
        "timeframe": "IMMEDIATE|URGENT|ROUTINE"
      }
    ],
    "clinicalInsights": ["insight 1", "insight 2"],
    "baselineComparison": {
      "parameter": "heartRate",
      "currentValue": 145,
      "baselineAvg": 75,
      "percentDeviation": 93.3,
      "trend": "INCREASING"
    }
  },
  "notifications": [
    {
      "recipient": "Dr. Name",
      "role": "PHYSICIAN",
      "priority": "STAT|URGENT|ROUTINE",
      "message": "notification message",
      "channels": ["PAGER", "SMS"]
    }
  ]
}
```

✅ **Checkpoint:** System prompt is configured.

---

### Part 3: Configure Agent Tools

Reference: [`../../watsonx-agent/tools/SETUP_GUIDE.md`](../../watsonx-agent/tools/SETUP_GUIDE.md)

#### Step 3.1: Set Up watsonx.data Connection

1. In watsonx Orchestrate, go to **Connections**
2. Click **Add Connection** → **watsonx.data**
3. Configure:
   - Name: `healthcare_watsonx_data`
   - Catalog: `iceberg_data`
   - Schema: `healthcare`
   - Host: [your watsonx.data host]
   - Port: `443`
   - Authentication: Service credentials
4. Test connection
5. Save

✅ **Checkpoint:** watsonx.data connection is active.

---

#### Step 3.2: Add Query Tools

Add all 5 SQL query tools. For each tool:

1. Go to agent → **Tools** → **Add Tool**
2. Select **SQL Query**
3. Configure using specifications from [`../../watsonx-agent/tools/SETUP_GUIDE.md`](../../watsonx-agent/tools/SETUP_GUIDE.md)

**Tool 1: query_patient_demographics**
- Retrieves patient demographic information
- See [`../../watsonx-agent/tools/01_query_patient_demographics.json`](../../watsonx-agent/tools/01_query_patient_demographics.json)

**Tool 2: query_vital_signs_baseline**
- Calculates patient's vital signs baseline from historical data
- See [`../../watsonx-agent/tools/02_query_vital_signs_baseline.json`](../../watsonx-agent/tools/02_query_vital_signs_baseline.json)

**Tool 3: query_recent_encounters**
- Gets current and recent encounter information
- See [`../../watsonx-agent/tools/03_query_recent_encounters.json`](../../watsonx-agent/tools/03_query_recent_encounters.json)

**Tool 4: query_active_medications**
- Retrieves current medications that may affect vitals
- See [`../../watsonx-agent/tools/04_query_active_medications.json`](../../watsonx-agent/tools/04_query_active_medications.json)

**Tool 5: query_diagnoses_history**
- Gets relevant diagnoses for clinical context
- See [`../../watsonx-agent/tools/05_query_diagnoses_history.json`](../../watsonx-agent/tools/05_query_diagnoses_history.json)

✅ **Checkpoint:** All 5 tools are configured and tested.

---

#### Step 3.3: Enable Tools in Agent

1. Go to agent → **Configuration**
2. Scroll to **Available Tools**
3. Enable all 5 tools:
   - ☑ query_patient_demographics
   - ☑ query_vital_signs_baseline
   - ☑ query_recent_encounters
   - ☑ query_active_medications
   - ☑ query_diagnoses_history
4. Save

✅ **Checkpoint:** Tools are enabled in agent configuration.

---

### Part 4: Upload Knowledge Base

Reference: [`../../watsonx-agent/knowledge/`](../../watsonx-agent/knowledge/)

#### Step 4.1: Upload Clinical Knowledge Documents

1. In agent configuration, go to **Knowledge Base**
2. Upload the following documents:

**Document 1: Clinical Thresholds**
- File: [`../../watsonx-agent/knowledge/clinical-thresholds.pdf`](../../watsonx-agent/knowledge/clinical-thresholds.pdf)
- Purpose: Vital sign thresholds and alert classification

**Document 2: Intervention Guidelines**
- File: [`../../watsonx-agent/knowledge/intervention-guidelines.pdf`](../../watsonx-agent/knowledge/intervention-guidelines.pdf)
- Purpose: Evidence-based intervention protocols

**Document 3: Notification Rules**
- File: [`../../watsonx-agent/knowledge/notification-rules.pdf`](../../watsonx-agent/knowledge/notification-rules.pdf)
- Purpose: Care team notification protocols

3. Wait for documents to be processed
4. Verify all documents show as "Ready"

✅ **Checkpoint:** Knowledge base is uploaded and indexed.

---

### Part 5: Test Agent in watsonx Orchestrate

#### Step 5.1: Test with Sample Alert

1. Go to agent → **Test**
2. Use this test payload:

```json
{
  "alertId": "ALERT-1714502400-MRN123456",
  "patientId": "PAT-001",
  "mrn": "MRN123456",
  "timestamp": "2026-04-30T14:00:00Z",
  "alertType": "TACHYCARDIA",
  "severity": "CRITICAL",
  "location": {
    "unit": "ICU-A",
    "room": "101",
    "bed": "A"
  },
  "vitals": {
    "heartRate": {
      "value": 145,
      "unit": "bpm",
      "status": "critical"
    }
  },
  "thresholds": {
    "parameter": "heartRate",
    "currentValue": 145,
    "thresholdValue": 120,
    "direction": "above"
  },
  "requiresImmediate": true,
  "alertMessage": "CRITICAL: Heart rate 145 bpm exceeds threshold of 120 bpm"
}
```

3. Click **Send**
4. Verify agent response includes:
   - ✓ Risk level assessment
   - ✓ Confidence score
   - ✓ Recommended actions with priorities
   - ✓ Clinical insights
   - ✓ Baseline comparison
   - ✓ Notification recommendations

✅ **Checkpoint:** Agent successfully processes test alert and returns structured response.

---

#### Step 5.2: Test Different Alert Scenarios

Test with various alert types:

**Hypoxemia Alert:**
```json
{
  "alertType": "HYPOXEMIA",
  "severity": "CRITICAL",
  "vitals": {
    "oxygenSaturation": {
      "value": 85,
      "unit": "%",
      "status": "critical"
    }
  }
}
```

**Hypotension Alert:**
```json
{
  "alertType": "HYPOTENSION",
  "severity": "CRITICAL",
  "vitals": {
    "systolicBP": {
      "value": 75,
      "unit": "mmHg",
      "status": "critical"
    }
  }
}
```

✅ **Checkpoint:** Agent handles different alert types appropriately.

---

### Part 6: Configure Local Environment

#### Step 6.1: Update Environment File

Edit [`../../config/.env`](../../config/.env) and add watsonx Orchestrate settings:

```env
# watsonx Orchestrate Configuration
WXO_INSTANCE_URL=https://your-instance.watsonx.orchestrate.ibm.com
WXO_AGENT_ID_OR_NAME=icu-vitals-alert-analyzer
WXO_API_KEY=your-watsonx-orchestrate-api-key
WXO_AUTH_URL=https://iam.cloud.ibm.com/identity/token
WXO_TIMEOUT_SECONDS=60

# Enriched Alerts Topic
ENRICHED_ALERTS_TOPIC=icu.vitals.alerts.enriched
```

✅ **Checkpoint:** Environment file contains watsonx Orchestrate credentials.

---

#### Step 6.2: Create Enriched Alerts Topic

In Confluent Cloud:

1. Create topic: `icu.vitals.alerts.enriched`
2. Partitions: `1`
3. Register schema from [`../../schemas/vitals-alert-enriched.schema.json`](../../schemas/vitals-alert-enriched.schema.json)
   - Subject: `icu.vitals.alerts.enriched-value`
   - Type: `JSON`

✅ **Checkpoint:** Enriched alerts topic exists with schema.

---

### Part 7: Deploy Consumer Application

Reference: [`../../consumers/README.md`](../../consumers/README.md)

#### Step 7.1: Install Consumer Dependencies

```bash
cd ../../consumers
pip install -r requirements.txt
```

✅ **Checkpoint:** Dependencies install successfully.

---

#### Step 7.2: Start the Agent Consumer

```bash
python vitals_alert_agent_consumer.py
```

Expected log output:

```text
INFO Starting vitals alert agent consumer
INFO Connected to Kafka cluster
INFO Subscribed to topic: icu.vitals.alerts
INFO Waiting for alerts...
INFO Received alert: ALERT-1714502400-MRN123456
INFO Calling watsonx Orchestrate agent...
INFO Agent response received (confidence: 0.87)
INFO Published enriched alert to icu.vitals.alerts.enriched
INFO Committed offset
```

✅ **Checkpoint:** Consumer is running and processing alerts.

---

### Part 8: Verify End-to-End Flow

#### Step 8.1: Monitor Alert Processing

Keep the consumer running and monitor logs for:

1. **Alert consumption**: Alerts read from `icu.vitals.alerts`
2. **Agent calls**: Successful watsonx Orchestrate API calls
3. **Tool usage**: Agent querying patient data from watsonx.data
4. **Response validation**: Agent responses passing validation
5. **Enriched output**: Enriched alerts published to output topic

✅ **Checkpoint:** Complete flow is working end-to-end.

---

#### Step 8.2: Inspect Enriched Alerts

In Confluent Cloud:

1. Open topic `icu.vitals.alerts.enriched`
2. View messages
3. Verify enriched alerts contain:
   - Original alert data
   - Agent decision with risk level
   - Recommended actions
   - Clinical insights
   - Baseline comparison
   - Notification recommendations

✅ **Checkpoint:** Enriched alerts contain AI-generated recommendations.

---

#### Step 8.3: Use Validation Scripts

Run validation scripts from [`../../consumers/`](../../consumers/):

```bash
# Check enriched alerts topic
python check_enriched_topic.py

# Validate agent responses
python agent_response_validator.py
```

✅ **Checkpoint:** Validation scripts confirm data quality.

---

### Part 9: Test Specific Scenarios

#### Step 9.1: Test Medication-Related Alert

Ensure a patient in watsonx.data has beta-blocker medication, then generate a bradycardia alert.

Expected agent behavior:
- Identifies beta-blocker as potential cause
- Recommends medication review
- Adjusts risk assessment based on medication context

---

#### Step 9.2: Test Baseline Deviation

Generate an alert for a patient with historical vitals data.

Expected agent behavior:
- Compares current value to patient's baseline
- Calculates percent deviation
- Provides context: "Heart rate 93% above patient's 7-day baseline"

---

#### Step 9.3: Test Multi-Alert Scenario

Generate multiple alerts for the same patient in quick succession.

Expected agent behavior:
- Recognizes pattern of deterioration
- Escalates priority
- Recommends comprehensive assessment

✅ **Checkpoint:** Agent handles complex clinical scenarios appropriately.

---

## 🎉 Lab Complete!

### What You've Built

✅ **watsonx.data Integration**
- Healthcare database with patient medical records
- Iceberg tables for demographics, vitals, encounters, medications, diagnoses

✅ **watsonx Orchestrate Agent**
- AI-powered clinical decision support agent
- 5 SQL query tools for patient data retrieval
- Clinical knowledge base with evidence-based guidelines

✅ **Enriched Alert Pipeline**
- Consumer application integrating Kafka and watsonx Orchestrate
- Real-time alert enrichment with patient context
- Structured clinical recommendations and notifications

✅ **End-to-End Validation**
- Complete flow from raw vitals to AI-enhanced alerts
- Quality validation and monitoring

### Key Capabilities

**Context-Aware Analysis**
- Agent considers patient history, not just current vitals
- Compares against patient-specific baselines
- Identifies medication-related causes

**Evidence-Based Recommendations**
- Specific, actionable clinical guidance
- Prioritized by urgency and clinical significance
- Backed by knowledge base and patient data

**Intelligent Notifications**
- Role-based care team routing
- Priority levels (STAT, URGENT, ROUTINE)
- Contextual notification messages

---

## 📊 Understanding the Results

### Typical Agent Response

```json
{
  "agentDecision": {
    "riskLevel": "HIGH",
    "confidenceScore": 0.87,
    "recommendedActions": [
      {
        "priority": 1,
        "action": "Obtain 12-lead ECG immediately",
        "rationale": "Patient has history of AFib and current HR 145 bpm",
        "timeframe": "IMMEDIATE"
      },
      {
        "priority": 2,
        "action": "Review beta-blocker dosing",
        "rationale": "Sustained tachycardia despite metoprolol 50mg BID",
        "timeframe": "URGENT"
      }
    ],
    "clinicalInsights": [
      "Heart rate 93% above patient's 7-day baseline average of 75 bpm",
      "Patient on beta-blocker therapy - inadequate rate control",
      "History of atrial fibrillation increases stroke risk"
    ],
    "baselineComparison": {
      "parameter": "heartRate",
      "currentValue": 145,
      "baselineAvg": 75,
      "percentDeviation": 93.3,
      "trend": "INCREASING"
    }
  },
  "notifications": [
    {
      "recipient": "Dr. Michael Chen",
      "role": "PHYSICIAN",
      "priority": "STAT",
      "message": "CRITICAL: Patient John Doe (MRN123456) ICU-A-101A - Tachycardia 145 bpm, 93% above baseline. History of AFib. Recommend immediate ECG and medication review.",
      "channels": ["PAGER", "SMS"]
    }
  ]
}
```

### Agent Decision Factors

The agent considers:
1. **Current vitals** vs. normal ranges
2. **Patient baseline** from historical data
3. **Active medications** that affect vitals
4. **Medical history** and diagnoses
5. **Clinical guidelines** from knowledge base
6. **Trending patterns** over time

---

## 🐛 Troubleshooting

### Agent Not Calling Tools

**Symptoms**: Agent returns generic response without querying patient data

**Solutions**:
- Verify tools are enabled in agent configuration
- Check watsonx.data connection is active
- Review system prompt includes tool usage instructions
- Test tools individually in watsonx Orchestrate UI

---

### Tool Returns No Data

**Symptoms**: Tool executes but returns empty results

**Solutions**:
- Verify patient ID exists in watsonx.data tables
- Check SQL query syntax and table names
- Ensure date ranges are appropriate
- Test query directly in watsonx.data SQL workspace

---

### Consumer Connection Errors

**Symptoms**: Consumer fails to connect to watsonx Orchestrate

**Solutions**:
- Verify `WXO_INSTANCE_URL` is correct
- Check `WXO_API_KEY` is valid
- Ensure `WXO_AGENT_ID_OR_NAME` matches agent name
- Test authentication URL is accessible

---

### Schema Validation Errors

**Symptoms**: Enriched alerts fail to publish

**Solutions**:
- Verify enriched alerts schema is registered
- Check schema subject name: `icu.vitals.alerts.enriched-value`
- Validate agent response structure matches schema
- Review validation logs in consumer output

---

### Slow Agent Response

**Symptoms**: Agent takes >10 seconds to respond

**Solutions**:
- Optimize SQL queries with appropriate indexes
- Reduce query result limits
- Check watsonx.data cluster performance
- Consider caching frequently accessed data

---

## 💡 Best Practices

### Agent Configuration

1. **Temperature**: Keep at 0.3 for consistent clinical recommendations
2. **Max Tokens**: 2000 is sufficient for structured responses
3. **System Prompt**: Be specific about output format and clinical priorities
4. **Knowledge Base**: Keep documents focused and up-to-date

### Tool Design

1. **Query Optimization**: Use indexes on patient_id columns
2. **Result Limits**: Limit results to most relevant data
3. **Date Ranges**: Use appropriate lookback periods (7 days for baselines)
4. **Error Handling**: Tools should handle missing data gracefully

### Consumer Application

1. **Synchronous Processing**: Process one alert at a time for reliability
2. **Validation**: Always validate agent responses before publishing
3. **Error Recovery**: Log errors but continue processing
4. **Monitoring**: Track success rates and response times

### Production Deployment

1. **Clinical Validation**: Have physicians review agent recommendations
2. **Compliance**: Ensure HIPAA compliance for all data access
3. **Monitoring**: Set up alerts for agent failures or slow responses
4. **Feedback Loop**: Collect feedback from care team for continuous improvement

---

## 🔗 Resources

### Documentation
- [watsonx Agent README](../../watsonx-agent/README.md)
- [Tool Setup Guide](../../watsonx-agent/tools/SETUP_GUIDE.md)
- [Consumer Guide](../../consumers/README.md)
- [Deployment Guide](../../Healthcare_DEPLOYMENT_GUIDE.md)

### Knowledge Base
- [Clinical Thresholds](../../watsonx-agent/knowledge/clinical-thresholds.md)
- [Intervention Guidelines](../../watsonx-agent/knowledge/intervention-guidelines.md)
- [Notification Rules](../../watsonx-agent/knowledge/notification-rules.md)

### SQL Scripts
- [Iceberg Tables](../../sql/iceberg/)
- [Flink Queries](../../sql/flink/)

### Schemas
- [Alert Schemas](../../schemas/)

---

## 🎯 Next Steps

### Enhance the System

1. **Add More Tools**: Create tools for lab results, imaging, procedures
2. **Expand Knowledge Base**: Add specialty-specific guidelines
3. **Implement Feedback**: Collect and incorporate clinical feedback
4. **Add Monitoring**: Set up dashboards for agent performance

### Production Readiness

1. **Security Audit**: Review access controls and encryption
2. **Performance Testing**: Load test with production volumes
3. **Clinical Validation**: Formal review by medical staff
4. **Compliance Review**: Ensure regulatory compliance

### Advanced Features

1. **Multi-Alert Correlation**: Detect patterns across multiple alerts
2. **Predictive Analytics**: Forecast patient deterioration
3. **Care Plan Integration**: Link recommendations to care plans
4. **Outcome Tracking**: Measure impact on patient outcomes

---

## 📝 Lab Completion Checklist

- [ ] watsonx.data tables created and populated
- [ ] watsonx Orchestrate agent configured
- [ ] All 5 query tools working
- [ ] Knowledge base uploaded
- [ ] Agent tested with sample alerts
- [ ] Consumer application deployed
- [ ] Enriched alerts flowing to output topic
- [ ] End-to-end validation successful
- [ ] Different alert scenarios tested
- [ ] Documentation reviewed

---

**Congratulations!** You've built a production-ready AI-powered clinical decision support system that combines real-time streaming data with intelligent analysis and evidence-based recommendations.

**Lab Version**: 1.0  
**Last Updated**: 2026-05-06  
**Maintained By**: Clinical Informatics Team