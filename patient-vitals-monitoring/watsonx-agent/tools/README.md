# watsonx Orchestrate Agent Tools

This directory contains the SQL query tool definitions for the ICU Vitals Alert Analyzer agent. These tools enable the agent to query patient medical history from watsonx.data to provide context-aware clinical decision support.

## Overview

The agent uses 5 SQL query tools to gather comprehensive patient context:

1. **query_patient_demographics** - Basic patient information
2. **query_vital_signs_baseline** - Historical vital signs statistics
3. **query_recent_encounters** - Current and recent hospital encounters
4. **query_active_medications** - Current medications affecting vitals
5. **query_diagnoses_history** - Active and historical diagnoses

## Tool Files

Each tool is defined in a separate JSON file with:
- Tool name and description
- SQL query with parameters
- Connection details (watsonx.data)
- Output format specification
- Usage notes and clinical interpretation guidelines
- Example inputs and outputs

## Setting Up Tools in watsonx Orchestrate

### Prerequisites

1. **watsonx.data Connection**
   - Catalog: `iceberg_data`
   - Schema: `healthcare`
   - Tables must be created (see `confluent-healthcare/sql/iceberg/`)

2. **watsonx Orchestrate Access**
   - Agent builder permissions
   - SQL tool creation permissions
   - watsonx.data connection configured

### Step-by-Step Setup

#### 1. Configure watsonx.data Connection

In watsonx Orchestrate:
1. Navigate to **Connections** → **Add Connection**
2. Select **watsonx.data**
3. Configure:
   - **Name**: `healthcare_watsonx_data`
   - **Catalog**: `iceberg_data`
   - **Schema**: `healthcare`
   - **Authentication**: Use service credentials
4. Test connection and save

#### 2. Create SQL Query Tools

For each tool (01-05), follow these steps:

##### Tool 1: query_patient_demographics

1. Go to your agent → **Tools** → **Add Tool**
2. Select **SQL Query**
3. Configure:
   - **Name**: `query_patient_demographics`
   - **Description**: Copy from `01_query_patient_demographics.json`
   - **Connection**: Select `healthcare_watsonx_data`
   - **Query**: Copy SQL from the JSON file
   - **Parameters**:
     - `patient_id` (string, required)
   - **Output Schema**: Define based on output_format in JSON

4. **Test the tool**:
   ```json
   {
     "patient_id": "PAT-001"
   }
   ```

5. Save the tool

##### Tool 2: query_vital_signs_baseline

1. Add Tool → SQL Query
2. Configure:
   - **Name**: `query_vital_signs_baseline`
   - **Description**: Copy from `02_query_vital_signs_baseline.json`
   - **Connection**: `healthcare_watsonx_data`
   - **Query**: Copy SQL from JSON
   - **Parameters**:
     - `patient_id` (string, required)
     - `days_back` (integer, optional, default: 7)
   - **Output Schema**: Array of vital sign statistics

3. Test and save

##### Tool 3: query_recent_encounters

1. Add Tool → SQL Query
2. Configure:
   - **Name**: `query_recent_encounters`
   - **Description**: Copy from `03_query_recent_encounters.json`
   - **Connection**: `healthcare_watsonx_data`
   - **Query**: Copy SQL from JSON
   - **Parameters**:
     - `patient_id` (string, required)
     - `include_past_encounters` (boolean, optional, default: true)
   - **Output Schema**: Array of encounter objects

3. Test and save

##### Tool 4: query_active_medications

1. Add Tool → SQL Query
2. Configure:
   - **Name**: `query_active_medications`
   - **Description**: Copy from `04_query_active_medications.json`
   - **Connection**: `healthcare_watsonx_data`
   - **Query**: Copy SQL from JSON
   - **Parameters**:
     - `patient_id` (string, required)
     - `include_recently_discontinued` (boolean, optional, default: false)
   - **Output Schema**: Array of medication objects

3. Test and save

##### Tool 5: query_diagnoses_history

1. Add Tool → SQL Query
2. Configure:
   - **Name**: `query_diagnoses_history`
   - **Description**: Copy from `05_query_diagnoses_history.json`
   - **Connection**: `healthcare_watsonx_data`
   - **Query**: Copy SQL from JSON
   - **Parameters**:
     - `patient_id` (string, required)
     - `include_historical` (boolean, optional, default: true)
   - **Output Schema**: Array of diagnosis objects

3. Test and save

#### 3. Configure Agent to Use Tools

1. Go to your agent → **Configuration**
2. Under **Available Tools**, enable all 5 tools
3. Update **System Prompt** to instruct agent on tool usage:

```
You are an ICU clinical decision support agent analyzing critical vitals alerts.

When you receive an alert, follow this workflow:

1. Extract patient_id from the alert
2. Call query_patient_demographics to get basic patient info
3. Call query_vital_signs_baseline to get historical baselines
4. Call query_recent_encounters to understand current clinical context
5. Call query_active_medications to identify medications affecting vitals
6. Call query_diagnoses_history to understand relevant medical conditions

Then analyze:
- Compare current vitals to patient's baseline (not just normal ranges)
- Consider medications that may affect vitals
- Evaluate in context of current diagnoses
- Assess clinical significance and risk level
- Recommend specific, evidence-based interventions
- Prioritize actions by urgency
- Identify appropriate care team members to notify

Provide structured output with:
- Risk level (CRITICAL, HIGH, MODERATE, LOW)
- Confidence score (0.0-1.0)
- Recommended actions with priorities and timeframes
- Clinical insights and baseline comparisons
- Care team notifications with priority levels
```

4. Save agent configuration

#### 4. Test the Complete Agent

Use this test payload:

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

Verify the agent:
1. Calls all relevant tools
2. Retrieves patient context
3. Provides clinical analysis
4. Returns structured recommendations
5. Includes confidence scores

## Tool Usage Patterns

### Typical Agent Workflow

```
Alert Received
    ↓
query_patient_demographics(patient_id)
    ↓
query_vital_signs_baseline(patient_id, days_back=7)
    ↓
query_recent_encounters(patient_id, include_past=true)
    ↓
query_active_medications(patient_id)
    ↓
query_diagnoses_history(patient_id, include_historical=true)
    ↓
Analyze & Generate Recommendations
    ↓
Return Structured Response
```

### Tool Call Optimization

- **Always call**: demographics, baseline, encounters
- **Conditionally call**: 
  - medications (if alert type suggests medication effect)
  - diagnoses (if complex clinical context needed)
- **Parallel execution**: Tools can be called in parallel for faster response

## Clinical Decision Logic

### Risk Level Assessment

**CRITICAL**:
- Vital sign >40% from baseline
- Multiple abnormal vitals
- Known high-risk diagnoses (sepsis, heart failure)
- Medication-related emergency

**HIGH**:
- Vital sign 20-40% from baseline
- Single critical vital
- Concerning trend
- Requires urgent intervention

**MODERATE**:
- Vital sign 10-20% from baseline
- Stable but abnormal
- Routine monitoring needed

**LOW**:
- Vital sign <10% from baseline
- Expected variation
- No immediate action needed

### Confidence Score Factors

- **High confidence (>0.8)**:
  - Sufficient baseline data (>20 measurements)
  - Clear clinical context
  - Consistent with diagnoses/medications
  - Well-established guidelines

- **Medium confidence (0.5-0.8)**:
  - Limited baseline data (10-20 measurements)
  - Some clinical ambiguity
  - Multiple possible causes

- **Low confidence (<0.5)**:
  - Insufficient baseline data (<10 measurements)
  - Conflicting information
  - Unclear clinical picture
  - Recommend additional assessment

## Troubleshooting

### Tool Not Returning Data

1. **Check patient_id format**: Must match database format
2. **Verify data exists**: Query watsonx.data directly
3. **Check date ranges**: Historical queries may return empty if no data in range
4. **Review connection**: Ensure watsonx.data connection is active

### Slow Tool Performance

1. **Optimize queries**: Add indexes on patient_id, timestamp columns
2. **Limit result sets**: Use appropriate date ranges
3. **Check data volume**: Large tables may need partitioning
4. **Monitor watsonx.data**: Check cluster performance

### Incorrect Results

1. **Validate SQL**: Test queries in watsonx.data SQL editor
2. **Check data quality**: Verify source data accuracy
3. **Review calculations**: Ensure aggregations are correct
4. **Update tool definitions**: Modify queries as needed

## Maintenance

### Weekly
- Monitor tool performance metrics
- Review failed tool calls
- Check data freshness

### Monthly
- Optimize slow queries
- Update clinical interpretation guidelines
- Review and refine tool descriptions

### Quarterly
- Major query optimizations
- Schema updates if needed
- Clinical guideline reviews

## Security & Compliance

### Data Access
- Tools only access de-identified patient data
- All queries are logged for audit
- Role-based access control enforced

### HIPAA Compliance
- No PHI in tool names or descriptions
- Encrypted connections to watsonx.data
- Access logs maintained
- Regular security audits

## Support

### Issues
- Tool not working: Check connection and query syntax
- Incorrect results: Validate against source data
- Performance issues: Review query optimization

### Enhancements
- New tool requests: Submit with clinical rationale
- Query modifications: Test in watsonx.data first
- Schema changes: Coordinate with data team

---

**Document Version**: 1.0  
**Last Updated**: 2026-04-30  
**Maintained By**: Clinical Informatics Team