# watsonx Orchestrate Agent for ICU Vitals Alerts

## Overview
This directory contains the configuration and knowledge base for the watsonx Orchestrate agent that provides clinical decision support for ICU vitals alerts.

## Agent Purpose
The **ICU Vitals Alert Analyzer** agent:
- Analyzes critical vitals alerts from Confluent Kafka
- Queries patient medical history from watsonx.data
- Compares current vitals against patient baselines
- Provides evidence-based clinical recommendations
- Generates prioritized care team notifications
- Assesses risk levels with confidence scores

## Directory Structure
```
watsonx-agent/
├── README.md                          # This file
├── knowledge/                         # Knowledge base documents
│   ├── clinical-thresholds.md        # Vital sign thresholds and alert classification
│   ├── intervention-guidelines.md    # Medical intervention protocols
│   └── notification-rules.md         # Care team notification rules
└── tools/                            # Agent tool configurations (defined in watsonx UI)
```

## Knowledge Base Documents

### 1. clinical-thresholds.md
**Purpose**: Defines clinical thresholds for vital signs and alert severity classification

**Contents**:
- Normal ranges for all vital signs (heart rate, BP, SpO2, temperature, respiratory rate)
- Critical vs. high vs. medium alert criteria
- Age-specific considerations
- Special population guidelines
- Medication considerations
- Trending and pattern recognition

**Usage**: Agent references this to assess alert severity and clinical significance

### 2. intervention-guidelines.md
**Purpose**: Provides evidence-based intervention protocols for each alert type

**Contents**:
- Immediate assessment steps
- Common causes for each alert type
- Specific interventions by condition
- Medication reviews
- Escalation criteria
- Diagnostic workup recommendations

**Usage**: Agent uses this to generate specific, actionable clinical recommendations

### 3. notification-rules.md
**Purpose**: Defines care team notification protocols

**Contents**:
- Notification priority levels (STAT, URGENT, ROUTINE)
- Role-based notification matrix
- Alert type-specific notifications
- Message templates
- Escalation pathways
- Multi-alert scenarios

**Usage**: Agent uses this to determine who to notify and with what priority

## Agent Tools

The agent has access to 5 SQL query tools that connect to watsonx.data:

### 1. query_patient_demographics
**Purpose**: Retrieve patient demographic information  
**Returns**: Name, age, gender, primary physician, emergency contacts

### 2. query_vital_signs_baseline
**Purpose**: Calculate patient's vital signs baseline from historical data  
**Returns**: Average, min, max, standard deviation for each vital sign type

### 3. query_recent_encounters
**Purpose**: Get current and recent encounter information  
**Returns**: Admission dates, diagnoses, attending physicians, locations

### 4. query_active_medications
**Purpose**: Retrieve current medications that may affect vitals  
**Returns**: Medication names, dosages, routes, indications

### 5. query_diagnoses_history
**Purpose**: Get relevant diagnoses for clinical context  
**Returns**: Diagnosis codes, descriptions, dates, status

## Agent Configuration

### Model Settings
```yaml
Model: granite-3.1-8b-instruct
Temperature: 0.3
Max Tokens: 2000
```

### System Prompt
The agent uses a specialized system prompt that instructs it to:
1. Review current vital signs and alert type
2. Query patient history using available tools
3. Compare against baseline
4. Consider medications and diagnoses
5. Assess clinical significance
6. Recommend specific interventions
7. Prioritize actions by urgency
8. Identify care team to notify

See `DEPLOYMENT_GUIDE.md` for the complete system prompt.

## Input Format

The agent receives alerts in the following format:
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
  "requiresImmediate": true
}
```

## Output Format

The agent returns structured clinical decisions:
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
      }
    ],
    "clinicalInsights": [
      "Heart rate 93% above patient's 7-day baseline average",
      "Sustained tachycardia despite beta-blocker therapy"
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
      "message": "CRITICAL: Patient John Doe (MRN123456) ICU-A-101A - Tachycardia 145 bpm...",
      "channels": ["PAGER", "SMS"]
    }
  ]
}
```

## Testing the Agent

### 1. Test in watsonx Orchestrate UI
1. Navigate to your agent in watsonx Orchestrate
2. Use the **Test** interface
3. Paste a sample alert payload
4. Verify the agent:
   - Calls appropriate tools
   - Returns structured response
   - Provides clinical recommendations
   - Includes confidence scores

### 2. Test with Consumer Application
```bash
cd confluent-healthcare/consumers
python vitals_alert_agent_consumer.py
```

Monitor logs to see agent processing in action.

## Updating the Agent

### Updating Knowledge Base
1. Edit the markdown files in `knowledge/` directory
2. Re-upload to watsonx Orchestrate agent
3. Test with sample alerts
4. Deploy updated agent

### Updating Tools
1. Modify SQL queries in watsonx Orchestrate UI
2. Test queries in watsonx.data first
3. Update tool configuration
4. Test agent with new tools

### Updating System Prompt
1. Edit system prompt in watsonx Orchestrate UI
2. Test with various alert scenarios
3. Verify response quality
4. Deploy updated prompt

## Performance Optimization

### Response Time
- **Target**: < 3 seconds (p95)
- **Optimization**: 
  - Optimize SQL queries
  - Use appropriate indexes
  - Limit result sets
  - Cache frequently accessed data

### Accuracy
- **Target**: > 95% clinically appropriate recommendations
- **Optimization**:
  - Refine system prompt
  - Update knowledge base
  - Add more clinical examples
  - Regular review by clinicians

### Cost
- **Optimization**:
  - Use appropriate model size
  - Optimize token usage
  - Batch similar queries
  - Cache common responses

## Maintenance

### Weekly
- Review agent performance metrics
- Check for failed tool calls
- Monitor response quality

### Monthly
- Update knowledge base with new guidelines
- Review and optimize SQL queries
- Analyze agent decision patterns
- Collect feedback from clinical staff

### Quarterly
- Major knowledge base updates
- Clinical guideline reviews
- Performance optimization
- Security audits

## Clinical Validation

### Before Production
- ✅ Review by attending physicians
- ✅ Validation against clinical guidelines
- ✅ Test with historical alert data
- ✅ Approval by medical director

### Ongoing
- Regular audits of agent recommendations
- Feedback collection from care team
- Comparison with actual clinical decisions
- Continuous improvement based on outcomes

## Compliance

### HIPAA
- All patient data queries logged
- Access controls enforced
- Encryption in transit and at rest
- Regular security assessments

### Clinical Standards
- Based on evidence-based guidelines
- Regular updates with new research
- Reviewed by clinical experts
- Aligned with hospital protocols

## Support

### Issues
- Report agent issues to: [your-support-email]
- Include alert ID and timestamp
- Provide agent response if available

### Enhancements
- Submit enhancement requests via: [your-process]
- Include clinical rationale
- Provide example scenarios

---

**Document Version**: 1.0  
**Last Updated**: 2026-04-30  
**Maintained By**: Clinical Informatics Team