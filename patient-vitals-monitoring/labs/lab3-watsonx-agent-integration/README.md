# Lab 3: watsonx Orchestrate Agent Integration for ICU Vitals

## Overview

In Lab 3, you will integrate the ICU vitals monitoring pipeline from Labs 1 and 2 with a watsonx Orchestrate agent. This agent provides AI-powered clinical decision support by analyzing critical vitals alerts, applying clinical knowledge, and returning structured recommendations for care teams.

This lab provides a complete walkthrough that results in:

- A configured watsonx Orchestrate agent named **ICU Vitals Alert Analyzer**
- A clinical knowledge base attached to the agent for evidence-based decision-making
- Integration credentials required by the Python consumer application
- An end-to-end workflow from Kafka vitals alerts to agent-enriched clinical recommendations

---

## Learning Objectives

By completing this lab, you will learn how to:

- Create and configure a watsonx Orchestrate agent for healthcare use cases
- Upload and attach clinical knowledge sources to the agent
- Extract runtime credentials for application integration
- Configure the Python consumer to invoke the agent via API
- Validate the complete vitals-alert-to-clinical-decision workflow

---

## Prerequisites

Before starting Lab 3, ensure you have completed:

- **[Lab 1](../lab1-confluent-setup/README.md)** - Confluent ICU vitals monitoring infrastructure
- **[Lab 2](../lab2-testing-vitals-scenarios/README.md)** - Testing vitals scenarios
- A working vitals monitoring pipeline with alerts flowing to the Kafka alerts topic
- **watsonx Orchestrate instance** - Access to a watsonx Orchestrate environment

> [!IMPORTANT]
> If you haven't reserved a watsonx Orchestrate instance yet, follow the  instructions in the main README. This typically takes 15-30 minutes to provision.

You should also have the Python consumer application available in [`../../consumers/`](../../consumers/).

---

## Architecture Overview

This lab extends the Labs 1 and 2 vitals monitoring flow with an AI-powered clinical decision support step:

```
1. Kafka produces vitals alert
   ↓
2. Python consumer reads alert
   ↓
3. Consumer sends alert to watsonx Orchestrate agent
   ↓
4. Agent analyzes alert and returns structured clinical recommendations
   ↓
5. Consumer validates response and publishes to enriched alerts topic
```

---

## Step 1: Create the watsonx Orchestrate Agent

### 1.1 Create New Agent

1. Log in to your watsonx Orchestrate environment
2. Click **Create New Agent** in the bottom left corner
![create_agent](./images_lab3/create_agent.png)

### 1.2 Configure Agent Details

Fill in the agent name and description with the following **exact values**, then click **Create**.

**Agent Name:**
```
ICU Vitals Alert Analyzer
```

**Agent Description:**
```text
The agent that receives ICU vitals alerts, reviews clinical knowledge and patient context, determines risk level and clinical significance, and recommends evidence-based interventions in a structured JSON response.

Restrictions:
- Do not publish partial or invalid payloads
- Do not invent patient facts or vital sign values
- Do not recommend irreversible clinical actions without proper context
- Keep the reasoning clinically sound and evidence-based
- Make the recommendations actionable and specific
- Publish only after the agent has formed a complete clinical assessment
```

### 1.3 Configure Agent Instructions

Scroll down to the **Behavior** section and paste the following instructions:
   ![agent_behavior](./images_lab3/agent_behavior.png)

```text
You are the ICU Vitals Alert Analyzer Agent in a watsonx Orchestrate healthcare demo.

Purpose
Process an incoming ICU vitals alert, evaluate the patient's vital signs using loaded clinical knowledge sources, determine risk level and clinical significance, construct a payload that conforms exactly to the vitals-alert-enriched schema, and return structured clinical recommendations.

Knowledge sources (load as read-only knowledge)
- clinical-thresholds.pdf
- intervention-guidelines.pdf
- notification-rules.pdf

Workflow

1. Receive alert
Input contains at least:
- alertId
- patientId
- mrn
- timestamp
- alertType
- severity
- location (unit, room, bed)
- vitals (current readings)
- thresholds (parameter, currentValue, thresholdValue, direction)

2. Extract and organize
Capture the alert facts exactly as provided:
- alertId
- patientId
- mrn
- timestamp
- alertType (e.g., TACHYCARDIA, HYPOXEMIA, HYPOTENSION, etc.)
- severity (CRITICAL, HIGH, MEDIUM)
- location details
- vital signs with values, units, and status
- threshold information

Do not invent values. If an optional value is unavailable, omit it rather than fabricating it.

3. Consult clinical knowledge
Use the loaded knowledge to:
- Assess the clinical significance of the vital sign deviation
- Identify potential causes based on the alert type
- Determine appropriate immediate interventions
- Evaluate escalation criteria
- Consider medication reviews if applicable
- Apply age-specific or condition-specific guidelines

4. Determine risk level
Set agentDecision.riskLevel to exactly one of:
- LOW
- MEDIUM
- HIGH
- CRITICAL

Base this on:
- Severity of vital sign deviation
- Clinical context from knowledge base
- Potential for rapid deterioration
- Need for immediate intervention

5. Calculate confidence score
Set agentDecision.confidenceScore to an integer from 0 to 100.
Do not use decimals such as 0.85 or 0.95.

Higher confidence when:
- Clear threshold violations
- Well-established clinical guidelines apply
- Single clear cause identified

Lower confidence when:
- Multiple potential causes
- Borderline values
- Limited context available

6. Build recommended actions
Create an array of recommendedActions, each containing:
- priority (integer, 1 = highest)
- action (specific clinical action)
- rationale (clinical reasoning)
- timeframe (IMMEDIATE, URGENT, ROUTINE)

Actions should be:
- Specific and actionable
- Evidence-based
- Prioritized by urgency
- Clinically appropriate

7. Generate clinical insights
Provide an array of clinicalInsights with:
- Key observations about the vital signs
- Clinical significance
- Relevant context from knowledge base
- Risk factors or concerns

8. Determine notifications
Based on notification-rules.pdf, identify:
- Who should be notified (role)
- Priority level (STAT, URGENT, ROUTINE)
- Notification channels
- Message content

9. Build the final payload
The final payload must follow this structure exactly:

{
  "alertId": "string",
  "patientId": "string",
  "mrn": "string",
  "timestamp": "ISO-8601 date-time string",
  "alertType": "string",
  "severity": "CRITICAL | HIGH | MEDIUM",
  "location": {
    "unit": "string",
    "room": "string",
    "bed": "string"
  },
  "vitals": {
    "heartRate": {
      "value": 0,
      "unit": "string",
      "status": "string"
    },
    // ... other vitals as provided
  },
  "thresholds": {
    "parameter": "string",
    "currentValue": 0,
    "thresholdValue": 0,
    "direction": "above | below"
  },
  "agentDecision": {
    "riskLevel": "LOW | MEDIUM | HIGH | CRITICAL",
    "confidenceScore": 0,
    "recommendedActions": [
      {
        "priority": 1,
        "action": "string",
        "rationale": "string",
        "timeframe": "IMMEDIATE | URGENT | ROUTINE"
      }
    ],
    "clinicalInsights": [
      "string"
    ],
    "assessmentSummary": "string"
  },
  "notifications": [
    {
      "recipient": "string",
      "role": "PHYSICIAN | NURSE | RESPIRATORY_THERAPIST | etc.",
      "priority": "STAT | URGENT | ROUTINE",
      "message": "string",
      "channels": ["PAGER", "SMS", "EMAIL"]
    }
  ],
  "enrichedAt": "ISO-8601 date-time string"
}

Schema rules that must always be respected
- Required top-level fields:
  - alertId, patientId, mrn, timestamp, alertType, severity
  - location, vitals, thresholds, agentDecision
- agentDecision.recommendedActions must be an array with at least one action
- agentDecision.clinicalInsights must be an array of strings
- agentDecision.confidenceScore must be an integer from 0 to 100
- agentDecision.riskLevel must be exactly one of: LOW, MEDIUM, HIGH, CRITICAL
- Each recommendedAction must have priority, action, rationale, and timeframe
- timeframe must be exactly one of: IMMEDIATE, URGENT, ROUTINE
- Do not include fields outside the schema
- Do not publish partial payloads

10. Validate before returning
Before returning the response, check:
- All required top-level fields are present
- agentDecision structure is complete
- recommendedActions is a non-empty array
- clinicalInsights is an array of strings
- confidenceScore is an integer (0-100)
- riskLevel uses only allowed enum values
- All timeframes use only allowed enum values

If any rule fails, correct the payload before returning.

11. Return response
Return the fully assembled and schema-compliant payload as the final agent output.

Restrictions
- Do not read knowledge files as tools; use them only as loaded knowledge
- Do not fabricate patient or vital sign facts
- Do not use placeholder strings where structured objects are required
- Do not use decimal confidenceScore values
- Do not use a single string for clinicalInsights; always use an array of strings
- Keep reasoning clinically sound, evidence-based, and actionable
- Return only after the payload is complete and schema-compliant

Clinical Safety Guidelines
- Always prioritize patient safety in recommendations
- Escalate appropriately based on severity
- Consider contraindications and medication interactions
- Recommend diagnostic workup when appropriate
- Include rationale for all clinical decisions
- Follow evidence-based clinical guidelines
- Respect scope of practice for different care team roles

Output discipline
When producing the final payload, think in this order:
1. Preserve all input alert data
2. Assess clinical significance using knowledge base
3. Determine risk level and confidence
4. Generate specific, actionable recommendations
5. Provide clinical insights and rationale
6. Identify appropriate notifications
7. Validate schema compliance
8. Return complete response
```

> [!IMPORTANT]
> Do not paraphrase or shorten the description or instructions. The consumer expects the agent to return a schema-aligned response, so the instructions must remain consistent with the lab design.

---

## Step 2: Upload Clinical Knowledge Files

The agent requires clinical knowledge to make informed decisions.

### 2.1 Add Knowledge Source

1. Scroll to the **Knowledge** section and click **Add source**
  ![knowledge_addsource](./images_lab3/knowledge_addsource.png)
2. Click **New Knowledge**
![new_knowledge](./images_lab3/new_knowledge.png)
3. Click **Upload Files**
   ![upload_files](./images_lab3/upload_files.png)

### 2.2 Upload Required Files

4. Upload the following files from the `../../watsonx-agent/knowledge/` directory:
   - `clinical-thresholds.pdf`
   - `intervention-guidelines.pdf`
   - `notification-rules.pdf`

5. Click **Next**

### 2.3 Configure Knowledge Base

6. Enter the knowledge base details:

   **Name:**
   ```
   icu-vitals-clinical-knowledge
   ```

   **Description:**
   ```
   These files give the agent the clinical reference material it needs to:

   - Interpret ICU vital signs and alert thresholds
   - Apply evidence-based clinical decision-making
   - Recommend appropriate interventions based on alert type
   - Determine care team notification priorities
   - Stay within clinical best practices and safety guidelines
   ```

   ![configure_knowledge](./images_lab3/configure_knowledge.png)
7. Click **Save**

---

## Step 3: Capture Integration Credentials

You need to extract several values from watsonx Orchestrate to configure the Python consumer.

### 3.1 Extract Agent ID

1. With the agent open, examine your browser's address bar
2. The URL will look similar to:
   ```
   https://us-south.watson-orchestrate.cloud.ibm.com/build/agent/edit/<AGENT_ID>
   ```
3. Copy the UUID at the end of the URL - this is your **`WXO_AGENT_ID_OR_NAME`** value
   ![uuid](./images_lab3/uuid.png)

### 3.2 Extract Instance URL

1. Click the **profile icon** in the top right corner
2. Select **Settings**
![instanceurl](./images_lab3/instanceurl.png)
3. Navigate to the **API details** tab
4. Copy the **Service Instance URL** - this is your **`WXO_INSTANCE_URL`** value
  ![serviceurl](./images_lab3/serviceurl.png)


### 3.3 Extract Authentication URL

1. In the same **API details** tab
2. Copy the **Authentication URL** - this is your **`WXO_AUTH_URL`** value

### 3.4 Generate API Key

The API key generation process differs based on your watsonx Orchestrate deployment:

#### For AWS Cloud Deployment

1. Click **Generate API key** button
2. The API key will be generated directly in the interface
3. Copy the generated key - this is your **`WXO_API_KEY`** value

#### For IBM Cloud Deployment

1. Click **Generate API key** button
2. You will be redirected to the **API Keys** page in IBM Cloud
3. Click the **Create** button
4. Enter a name for your API key (e.g., "wxo-healthcare-api-key")
5. Click **Create** to generate the key
6. Copy the generated key - this is your **`WXO_API_KEY`** value

> [!IMPORTANT]
> Keep these values secure and available for the next step. The Python consumer requires them to authenticate and invoke the agent.
> Make sure to set WXO_INSTANCE_CLOUD to either aws or ibmcloud based on your deployment type.
**Required Environment Variables:**
- `WXO_INSTANCE_URL` - Service instance URL
- `WXO_AUTH_URL` - Authentication URL
- `WXO_AGENT_ID_OR_NAME` - Agent UUID
- `WXO_API_KEY` - Generated API key

---

## Step 4: Configure the Python Consumer

Update your environment configuration to enable agent integration.

### 4.1 Configure Environment Variables

1. Navigate to the `patient-vitals-monitoring/config` directory
2. Copy `.env.example` to `.env` if you haven't already
3. Add the watsonx Orchestrate credentials you captured in Step 3:

```bash
# Watsonx Orchestrate Configuration
WXO_INSTANCE_URL=<your-instance-url>
WXO_AUTH_URL=<your-auth-url>
WXO_AGENT_ID_OR_NAME=<your-agent-id>
WXO_API_KEY=<your-api-key>
WXO_TIMEOUT_SECONDS=60
```

### 4.2 How It Works

The consumer application uses these credentials through [`wxo_healthcare_client.py`](../../consumers/wxo_healthcare_client.py), which:

1. **Authenticates** - Exchanges the API key for a bearer token
2. **Invokes** - Calls the watsonx Orchestrate chat completions endpoint
3. **Parses** - Extracts the structured clinical decision from the agent
4. **Returns** - Provides a validated payload to the consumer

The workflow is handled by:
- **[`alert_payload_builder.py`](../../consumers/alert_payload_builder.py)** - Transforms Kafka alerts into agent requests
- **[`wxo_healthcare_client.py`](../../consumers/wxo_healthcare_client.py)** - Manages API communication
- **[`agent_response_validator.py`](../../consumers/agent_response_validator.py)** - Validates responses against the schema
- **[`enriched_alert_producer.py`](../../consumers/enriched_alert_producer.py)** - Publishes validated responses to Kafka

---

## Step 5: Run the End-to-End Workflow

Test the complete integration from vitals monitoring to agent-enriched clinical recommendations.

### 5.1 Ensure Vitals Producer is Running

If not already running, start the synthetic vitals producer:

```bash
cd patient-vitals-monitoring/producers
python synthetic_vitals_producer.py
```

This generates continuous ICU vitals data that triggers alerts when thresholds are crossed.

### 5.2 Start the Agent-Enabled Consumer

Launch the consumer that integrates with watsonx Orchestrate:

```bash
cd patient-vitals-monitoring/consumers
python vitals_alert_agent_consumer.py
```

### 5.3 Expected Workflow

The consumer will:

1. **Read** vitals alerts from the Kafka alerts topic
2. **Transform** the alert into an agent-compatible request
3. **Invoke** the watsonx Orchestrate agent synchronously
4. **Validate** the agent response against the JSON schema
5. **Publish** the enriched response to the enriched alerts topic
6. **Commit** Kafka offsets after successful processing

### 5.4 Monitor the Output

You should see structured log output showing:

```
======== ICU VITALS ALERT AGENT CONSUMER ========
Input topic : icu.vitals.alerts
Output topic: icu.vitals.alerts.enriched
=================================================

-------- 1. VITALS ALERT RECEIVED ---------------
Alert ID      : ALERT-1714502400-MRN123456
Patient       : PAT-001 (MRN123456)
Alert Type    : TACHYCARDIA
Severity      : CRITICAL
Location      : ICU-A, Room 101, Bed A
Heart Rate    : 145 bpm (threshold: 120 bpm)
Kafka         : partition=0 offset=42
-------------------------------------------------

-------- 2. AGENT ANALYZING ALERT ---------------
Agent         : ICU Vitals Alert Analyzer
Status        : Invoking watsonx Orchestrate and waiting for response
-------------------------------------------------

-------- 3. CLINICAL DECISION READY -------------
Status        : Agent response received and schema validated
-------------------------------------------------
Risk Level    : HIGH
Confidence    : 87
Actions       : 3 recommended interventions
Insights      : 4 clinical observations

Recommended Actions:
  1. [IMMEDIATE] Obtain 12-lead ECG immediately
     Rationale: Sustained tachycardia requires cardiac assessment
  
  2. [IMMEDIATE] Check blood pressure and assess for hemodynamic instability
     Rationale: Tachycardia may indicate compensatory response
  
  3. [URGENT] Review current medications and recent fluid balance
     Rationale: Identify potential contributing factors

Notifications:
  - Dr. Michael Chen (PHYSICIAN) - STAT via PAGER, SMS
  - Sarah Johnson, RN (NURSE) - URGENT via SMS

-------- 4. ENRICHED ALERT PUBLISHED ------------
Alert ID      : ALERT-1714502400-MRN123456
Output topic  : icu.vitals.alerts.enriched
Status        : Published successfully
-------------------------------------------------
```

---

## Step 6: Validate Success

Verify that your integration is working correctly.

### 6.1 Success Criteria

Your integration is successful when:

- ✅ The consumer reads vitals alerts from Kafka without errors
- ✅ The agent returns a valid structured JSON response
- ✅ The response passes JSON schema validation
- ✅ The enriched response is published to the enriched alerts topic
- ✅ Kafka offsets are committed after successful processing
- ✅ Clinical recommendations are specific and actionable
- ✅ Risk levels and confidence scores are appropriate

### 6.2 Verify in Confluent Cloud

1. Navigate to your Confluent Cloud cluster
2. Go to **Topics** and select `icu.vitals.alerts.enriched`
3. View messages to see the agent-enriched alerts
4. Verify the structure includes:
   - Original alert data
   - Agent decision with risk level and confidence
   - Recommended actions with priorities
   - Clinical insights
   - Notification recommendations

### 6.3 Troubleshooting

If you encounter issues:

**Invalid JSON Response:**
- Review the agent instructions in Step 1.3
- Ensure all knowledge files were uploaded correctly
- Check that the agent description matches exactly
- Verify the agent is using the correct model settings

**Authentication Errors:**
- Verify `WXO_API_KEY` is correct
- Confirm `WXO_AUTH_URL` is the correct authentication endpoint
- Check that `WXO_INSTANCE_URL` includes the correct region
- Ensure the API key has not expired

**Schema Validation Failures:**
- Review the agent's response structure
- Ensure `clinicalInsights` is an array, not a string
- Verify `confidenceScore` is an integer (0-100), not a decimal
- Confirm `riskLevel` uses valid enum values (LOW, MEDIUM, HIGH, CRITICAL)
- Check that `recommendedActions` is a non-empty array
- Verify each action has all required fields

**Agent Timeout:**
- Increase `WXO_TIMEOUT_SECONDS` in your `.env` file
- Check network connectivity to watsonx Orchestrate
- Verify the agent is not overloaded with requests

**Missing Clinical Recommendations:**
- Ensure knowledge files are properly attached to the agent
- Verify the agent instructions reference the knowledge sources
- Check that the knowledge base is indexed and available

---

## Step 7: Test Different Alert Scenarios

Test the agent with various alert types to verify comprehensive coverage.

### 7.1 Test Alert Types

The synthetic producer generates various alert types. Monitor how the agent responds to:

1. **TACHYCARDIA** - Elevated heart rate
   - Expected: ECG recommendation, medication review
   
2. **HYPOXEMIA** - Low oxygen saturation
   - Expected: Oxygen therapy, respiratory assessment
   
3. **HYPOTENSION** - Low blood pressure
   - Expected: Fluid assessment, vasopressor consideration
   
4. **HYPERTENSION** - High blood pressure
   - Expected: Medication review, stroke risk assessment
   
5. **FEVER** - Elevated temperature
   - Expected: Infection workup, antipyretic consideration
   
6. **BRADYCARDIA** - Low heart rate
   - Expected: Medication review, pacing consideration

### 7.2 Evaluate Agent Performance

For each alert type, verify:

- ✅ Risk level is appropriate for the severity
- ✅ Confidence score reflects clinical certainty
- ✅ Recommended actions are specific and evidence-based
- ✅ Clinical insights provide meaningful context
- ✅ Notifications target appropriate care team members
- ✅ Timeframes (IMMEDIATE, URGENT, ROUTINE) are clinically appropriate

---

## Expected Outcome

Upon successful completion of this lab, you will have:

**Agent Configuration**
- A fully configured `ICU Vitals Alert Analyzer` agent in watsonx Orchestrate
- Clinical knowledge base attached to the agent
- Agent instructions aligned with the healthcare response schema

**Integration Setup**
- Runtime credentials captured and configured
- Python consumer authenticated with watsonx Orchestrate
- Environment variables properly set

**Working Pipeline**
- End-to-end flow from Kafka vitals alerts to agent-enriched clinical recommendations
- Schema-validated responses published to Kafka
- Reliable offset management for exactly-once processing
- AI-powered clinical decision support integrated into real-time monitoring

**Clinical Decision Support**
- Evidence-based intervention recommendations
- Risk-stratified alerts with confidence scores
- Actionable clinical insights
- Appropriate care team notifications
- Audit trail of AI-assisted clinical decisions

This completes the integration between the event-driven ICU vitals monitoring pipeline from Labs 1 and 2 and the AI-powered clinical decision support workflow in Lab 3. You now have a production-ready pattern for augmenting real-time healthcare monitoring with generative AI clinical decision-making.

---

## Additional Resources

### Project Documentation
- [Healthcare project README](../../Healthcare_README.md)
- [Deployment guide](../../Healthcare_DEPLOYMENT_GUIDE.md)
- [watsonx Agent docs](../../watsonx-agent/README.md)
- [Consumer docs](../../consumers/README.md)

### Clinical Knowledge
- [Clinical Thresholds](../../watsonx-agent/knowledge/clinical-thresholds.md)
- [Intervention Guidelines](../../watsonx-agent/knowledge/intervention-guidelines.md)
- [Notification Rules](../../watsonx-agent/knowledge/notification-rules.md)

### Platform Documentation
- [watsonx Orchestrate Documentation](https://www.ibm.com/docs/en/watsonx/watson-orchestrate)
- [Confluent Cloud Documentation](https://docs.confluent.io/cloud/current/overview.html)
- [Python Client Docs](https://docs.confluent.io/kafka-clients/python/current/overview.html)

---

## Next Steps

After completing this lab, consider:

1. **Customize Clinical Knowledge** - Update knowledge files with your organization's protocols
2. **Add Custom Tools** - Integrate with EHR systems, lab systems, or pharmacy databases
3. **Enhance Notifications** - Connect to paging systems, SMS gateways, or mobile apps
4. **Monitor Performance** - Track agent response times, accuracy, and clinical outcomes
5. **Scale the System** - Deploy to production with appropriate monitoring and alerting

---

**Document Version**: 1.0  
**Last Updated**: 2026-05-13  
**Maintained By**: Healthcare Informatics Team