# watsonx Orchestrate Agent for ICU Vitals Alerts

## Overview
This directory contains the configuration and knowledge base for the watsonx Orchestrate agent that provides clinical decision support for ICU vitals alerts.

> **Getting Started:** For complete setup instructions, see [Lab 3: watsonx Agent Integration](../labs/lab3-watsonx-agent-integration/README.md)

## Agent Purpose
The **ICU Vitals Alert Analyzer** agent:
- Analyzes critical vitals alerts from Confluent Kafka
- Applies clinical knowledge and best practices
- Provides evidence-based clinical recommendations
- Generates prioritized care team notifications
- Assesses risk levels with confidence scores

## Directory Structure
```
watsonx-agent/
├── README.md                          # This file
└── knowledge/                         # Knowledge base documents
    ├── clinical-thresholds.md        # Vital sign thresholds and alert classification
    ├── intervention-guidelines.md    # Medical intervention protocols
    └── notification-rules.md         # Care team notification rules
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
2. Apply clinical knowledge from the knowledge base
3. Assess clinical significance and urgency
4. Recommend specific interventions with rationale
5. Prioritize actions by urgency
6. Identify care team to notify

See [Lab 3: watsonx Agent Integration](../labs/lab3-watsonx-agent-integration/README.md) for the complete agent configuration and system prompt, or refer to `../Healthcare_DEPLOYMENT_GUIDE.md` for deployment instructions.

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
      "Heart rate significantly elevated above normal threshold",
      "Requires immediate clinical assessment and intervention"
    ]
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

> **Detailed Testing Guide:** See [Lab 3, Steps 5-7](../labs/lab3-watsonx-agent-integration/README.md#step-5-run-the-end-to-end-workflow) for complete testing instructions

### 1. Test in watsonx Orchestrate UI
1. Navigate to your agent in watsonx Orchestrate
2. Use the **Test** interface
3. Paste a sample alert payload
4. Verify the agent:
   - Returns structured response
   - Provides clinical recommendations
   - Includes confidence scores
   - Applies knowledge base appropriately

### 2. Test with Consumer Application
```bash
cd ../consumers
python vitals_alert_agent_consumer.py
```

Monitor logs to see agent processing in action. See [Lab 3](../labs/lab3-watsonx-agent-integration/README.md) for expected output and validation steps.

## Updating the Agent

### Updating Knowledge Base
1. Edit the markdown files in `knowledge/` directory
2. Re-upload to watsonx Orchestrate agent
3. Test with sample alerts
4. Deploy updated agent

### Updating System Prompt
1. Edit system prompt in watsonx Orchestrate UI
2. Test with various alert scenarios
3. Verify response quality
4. Deploy updated prompt

## Performance Optimization

### Response Time
- **Target**: < 3 seconds (p95)
- **Optimization**:
  - Optimize agent prompt
  - Streamline knowledge base
  - Use appropriate model settings

### Accuracy
- **Target**: > 95% clinically appropriate recommendations
- **Optimization**:
  - Refine system prompt
  - Update knowledge base with latest guidelines
  - Add more clinical examples
  - Regular review by clinicians

### Cost
- **Optimization**:
  - Use appropriate model size
  - Optimize token usage in prompts
  - Efficient knowledge base structure

## Maintenance

### Weekly
- Review agent performance metrics
- Check for failed tool calls
- Monitor response quality

### Monthly
- Update knowledge base with new guidelines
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

### Documentation
- [Lab 3: watsonx Agent Integration](../labs/lab3-watsonx-agent-integration/README.md) - Complete setup guide
- [Healthcare Deployment Guide](../Healthcare_DEPLOYMENT_GUIDE.md) - Production deployment
- [Main README](../README.md) - Project overview

### Issues
- Report agent issues to: [your-support-email]
- Include alert ID and timestamp
- Provide agent response if available

### Enhancements
- Submit enhancement requests via: [your-process]
- Include clinical rationale
- Provide example scenarios

---

**Document Version**: 1.1
**Last Updated**: 2026-05-14
**Maintained By**: Clinical Informatics Team