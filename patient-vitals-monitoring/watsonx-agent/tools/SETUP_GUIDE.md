# Quick Setup Guide for watsonx Orchestrate Tools

This guide provides step-by-step instructions for adding the 5 SQL query tools to your watsonx Orchestrate agent through the UI.

## Prerequisites Checklist

- [ ] watsonx Orchestrate instance access
- [ ] Agent created in watsonx Orchestrate
- [ ] watsonx.data connection configured
- [ ] Healthcare database tables created in watsonx.data
- [ ] Agent builder permissions

## Connection Setup

### Step 1: Configure watsonx.data Connection

1. In watsonx Orchestrate, go to **Connections**
2. Click **Add Connection** → **watsonx.data**
3. Fill in details:
   ```
   Name: healthcare_watsonx_data
   Catalog: iceberg_data
   Schema: healthcare
   Host: [your-watsonx-data-host]
   Port: 443
   Authentication: Service credentials
   ```
4. Click **Test Connection**
5. Click **Save**

## Tool Configuration

### Tool 1: query_patient_demographics

**Purpose**: Get basic patient information

1. Navigate to your agent → **Tools** → **Add Tool**
2. Select **SQL Query**
3. Fill in:

**Basic Information**:
```
Name: query_patient_demographics
Description: Retrieve patient demographic information including name, age, gender, primary physician, and emergency contacts from watsonx.data
```

**Connection**:
```
Connection: healthcare_watsonx_data
```

**SQL Query**:
```sql
SELECT 
  p.patient_id,
  p.mrn,
  p.first_name,
  p.last_name,
  p.date_of_birth,
  YEAR(CURRENT_DATE) - YEAR(p.date_of_birth) AS age,
  p.gender,
  p.primary_physician_id,
  p.primary_physician_name,
  p.emergency_contact_name,
  p.emergency_contact_phone,
  p.emergency_contact_relationship,
  p.address,
  p.city,
  p.state,
  p.zip_code,
  p.phone,
  p.email
FROM iceberg_data.healthcare.patient_demographics p
WHERE p.patient_id = :patient_id
```

**Parameters**:
- Name: `patient_id`
- Type: `string`
- Required: `Yes`
- Description: `Internal patient identifier`

**Test Input**:
```json
{
  "patient_id": "PAT-001"
}
```

4. Click **Test** to verify
5. Click **Save**

---

### Tool 2: query_vital_signs_baseline

**Purpose**: Calculate patient's vital signs baseline from historical data

1. Add Tool → SQL Query
2. Fill in:

**Basic Information**:
```
Name: query_vital_signs_baseline
Description: Calculate patient's vital signs baseline statistics from historical data over the past 7 days. Returns average, min, max, and standard deviation for each vital sign type to compare against current readings.
```

**Connection**:
```
Connection: healthcare_watsonx_data
```

**SQL Query**:
```sql
SELECT 
  vital_type,
  COUNT(*) as measurement_count,
  ROUND(AVG(value), 2) as avg_value,
  ROUND(MIN(value), 2) as min_value,
  ROUND(MAX(value), 2) as max_value,
  ROUND(STDDEV(value), 2) as stddev_value,
  unit
FROM iceberg_data.healthcare.vital_signs_history
WHERE patient_id = :patient_id
  AND measurement_timestamp >= CURRENT_TIMESTAMP - INTERVAL :days_back DAY
  AND value IS NOT NULL
GROUP BY vital_type, unit
ORDER BY vital_type
```

**Parameters**:
- Name: `patient_id`, Type: `string`, Required: `Yes`
- Name: `days_back`, Type: `integer`, Required: `No`, Default: `7`

**Test Input**:
```json
{
  "patient_id": "PAT-001",
  "days_back": 7
}
```

3. Test and Save

---

### Tool 3: query_recent_encounters

**Purpose**: Get current and recent encounter information

1. Add Tool → SQL Query
2. Fill in:

**Basic Information**:
```
Name: query_recent_encounters
Description: Get current and recent encounter information including admission dates, diagnoses, attending physicians, and locations. Essential for understanding the clinical context of the alert.
```

**Connection**:
```
Connection: healthcare_watsonx_data
```

**SQL Query**:
```sql
SELECT 
  e.encounter_id,
  e.patient_id,
  e.encounter_type,
  e.admission_date,
  e.discharge_date,
  e.status,
  e.primary_diagnosis_code,
  e.primary_diagnosis_description,
  e.attending_physician_id,
  e.attending_physician_name,
  e.location_unit,
  e.location_room,
  e.location_bed,
  e.admission_source,
  e.chief_complaint,
  CASE 
    WHEN e.discharge_date IS NULL THEN 'CURRENT'
    ELSE 'PAST'
  END as encounter_status,
  CASE 
    WHEN e.discharge_date IS NULL THEN 
      DATEDIFF(CURRENT_DATE, e.admission_date)
    ELSE 
      DATEDIFF(e.discharge_date, e.admission_date)
  END as length_of_stay_days
FROM iceberg_data.healthcare.encounters e
WHERE e.patient_id = :patient_id
  AND (
    e.discharge_date IS NULL 
    OR (:include_past_encounters = true AND e.discharge_date >= CURRENT_DATE - INTERVAL 30 DAY)
  )
ORDER BY 
  CASE WHEN e.discharge_date IS NULL THEN 0 ELSE 1 END,
  e.admission_date DESC
LIMIT 5
```

**Parameters**:
- Name: `patient_id`, Type: `string`, Required: `Yes`
- Name: `include_past_encounters`, Type: `boolean`, Required: `No`, Default: `true`

**Test Input**:
```json
{
  "patient_id": "PAT-001",
  "include_past_encounters": true
}
```

3. Test and Save

---

### Tool 4: query_active_medications

**Purpose**: Retrieve current medications that may affect vitals

1. Add Tool → SQL Query
2. Fill in:

**Basic Information**:
```
Name: query_active_medications
Description: Retrieve current active medications that may affect vital signs. Critical for understanding medication-related causes of abnormal vitals (e.g., beta-blockers causing bradycardia, vasopressors causing tachycardia).
```

**Connection**:
```
Connection: healthcare_watsonx_data
```

**SQL Query**:
```sql
SELECT 
  m.medication_id,
  m.patient_id,
  m.medication_name,
  m.generic_name,
  m.medication_class,
  m.dosage,
  m.route,
  m.frequency,
  m.start_date,
  m.end_date,
  m.status,
  m.indication,
  m.prescribing_physician,
  m.pharmacy_notes,
  CASE 
    WHEN m.medication_class IN ('BETA_BLOCKER', 'CALCIUM_CHANNEL_BLOCKER', 'ANTIARRHYTHMIC') THEN 'AFFECTS_HEART_RATE'
    WHEN m.medication_class IN ('VASOPRESSOR', 'INOTROPE') THEN 'AFFECTS_BLOOD_PRESSURE'
    WHEN m.medication_class IN ('OPIOID', 'SEDATIVE', 'BENZODIAZEPINE') THEN 'AFFECTS_RESPIRATORY_RATE'
    WHEN m.medication_class IN ('ANTIPYRETIC', 'NSAID') THEN 'AFFECTS_TEMPERATURE'
    ELSE 'OTHER'
  END as vital_sign_impact,
  DATEDIFF(CURRENT_TIMESTAMP, m.start_date) as days_on_medication
FROM iceberg_data.healthcare.medications m
WHERE m.patient_id = :patient_id
  AND (
    m.status = 'ACTIVE'
    OR (:include_recently_discontinued = true 
        AND m.status = 'DISCONTINUED' 
        AND m.end_date >= CURRENT_TIMESTAMP - INTERVAL 48 HOUR)
  )
ORDER BY 
  CASE 
    WHEN vital_sign_impact != 'OTHER' THEN 0 
    ELSE 1 
  END,
  m.start_date DESC
```

**Parameters**:
- Name: `patient_id`, Type: `string`, Required: `Yes`
- Name: `include_recently_discontinued`, Type: `boolean`, Required: `No`, Default: `false`

**Test Input**:
```json
{
  "patient_id": "PAT-001",
  "include_recently_discontinued": false
}
```

3. Test and Save

---

### Tool 5: query_diagnoses_history

**Purpose**: Get relevant diagnoses for clinical context

1. Add Tool → SQL Query
2. Fill in:

**Basic Information**:
```
Name: query_diagnoses_history
Description: Get relevant diagnoses for clinical context. Includes current active diagnoses and significant historical conditions that may affect vital sign interpretation and treatment decisions.
```

**Connection**:
```
Connection: healthcare_watsonx_data
```

**SQL Query**:
```sql
SELECT 
  d.diagnosis_id,
  d.patient_id,
  d.encounter_id,
  d.diagnosis_code,
  d.diagnosis_description,
  d.diagnosis_type,
  d.status,
  d.onset_date,
  d.resolved_date,
  d.severity,
  d.clinical_notes,
  d.diagnosing_physician,
  CASE 
    WHEN d.diagnosis_code LIKE 'I%' THEN 'CARDIOVASCULAR'
    WHEN d.diagnosis_code LIKE 'J%' THEN 'RESPIRATORY'
    WHEN d.diagnosis_code LIKE 'E%' THEN 'ENDOCRINE'
    WHEN d.diagnosis_code LIKE 'N%' THEN 'RENAL'
    WHEN d.diagnosis_code LIKE 'A%' OR d.diagnosis_code LIKE 'B%' THEN 'INFECTIOUS'
    WHEN d.diagnosis_code LIKE 'C%' OR d.diagnosis_code LIKE 'D%' THEN 'NEOPLASM'
    ELSE 'OTHER'
  END as diagnosis_category,
  CASE 
    WHEN d.resolved_date IS NULL THEN DATEDIFF(CURRENT_DATE, d.onset_date)
    ELSE DATEDIFF(d.resolved_date, d.onset_date)
  END as duration_days,
  CASE 
    WHEN d.status = 'ACTIVE' THEN 0
    WHEN d.status = 'CHRONIC' THEN 1
    WHEN d.status = 'RESOLVED' THEN 2
    ELSE 3
  END as status_priority
FROM iceberg_data.healthcare.diagnoses d
WHERE d.patient_id = :patient_id
  AND (
    d.status IN ('ACTIVE', 'CHRONIC')
    OR (:include_historical = true AND d.status = 'RESOLVED' AND d.resolved_date >= CURRENT_DATE - INTERVAL 90 DAY)
  )
ORDER BY 
  status_priority,
  d.onset_date DESC
LIMIT 20
```

**Parameters**:
- Name: `patient_id`, Type: `string`, Required: `Yes`
- Name: `include_historical`, Type: `boolean`, Required: `No`, Default: `true`

**Test Input**:
```json
{
  "patient_id": "PAT-001",
  "include_historical": true
}
```

3. Test and Save

---

## Agent Configuration

### Enable Tools in Agent

1. Go to your agent → **Configuration**
2. Scroll to **Available Tools**
3. Enable all 5 tools:
   - ☑ query_patient_demographics
   - ☑ query_vital_signs_baseline
   - ☑ query_recent_encounters
   - ☑ query_active_medications
   - ☑ query_diagnoses_history
4. Click **Save**

### Update System Prompt

1. In agent configuration, find **System Prompt**
2. Add tool usage instructions:

```
You are an ICU clinical decision support agent analyzing critical vitals alerts.

WORKFLOW:
When you receive an alert, follow these steps:

1. Extract patient_id from the alert
2. Call query_patient_demographics(patient_id) to get basic patient info
3. Call query_vital_signs_baseline(patient_id, days_back=7) to get historical baselines
4. Call query_recent_encounters(patient_id) to understand current clinical context
5. Call query_active_medications(patient_id) to identify medications affecting vitals
6. Call query_diagnoses_history(patient_id) to understand relevant medical conditions

ANALYSIS:
- Compare current vitals to patient's baseline (not just normal ranges)
- Consider medications that may affect vitals
- Evaluate in context of current diagnoses
- Assess clinical significance and risk level
- Recommend specific, evidence-based interventions
- Prioritize actions by urgency
- Identify appropriate care team members to notify

OUTPUT FORMAT:
Provide structured JSON response with:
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

3. Click **Save**

## Testing

### Test Complete Agent Flow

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
4. Verify agent:
   - ✓ Calls all 5 tools
   - ✓ Retrieves patient context
   - ✓ Provides clinical analysis
   - ✓ Returns structured recommendations
   - ✓ Includes confidence scores

## Troubleshooting

### Tool Returns No Data
- **Check**: Patient ID exists in database
- **Check**: Date ranges are appropriate
- **Check**: Connection is active

### Tool Returns Error
- **Check**: SQL syntax is correct
- **Check**: Table and column names match schema
- **Check**: Parameters are properly formatted

### Agent Doesn't Call Tools
- **Check**: Tools are enabled in agent configuration
- **Check**: System prompt includes tool usage instructions
- **Check**: Agent has permissions to use tools

### Slow Performance
- **Check**: Database indexes on patient_id columns
- **Check**: Query result limits are appropriate
- **Check**: watsonx.data cluster performance

## Next Steps

After setup:
1. ✓ Test with multiple patient scenarios
2. ✓ Upload knowledge base documents (see `../knowledge/`)
3. ✓ Configure agent model settings (temperature, max tokens)
4. ✓ Set up monitoring and logging
5. ✓ Deploy to production environment

## Support

For issues or questions:
- Review tool JSON files for detailed specifications
- Check watsonx Orchestrate documentation
- Contact clinical informatics team

---

**Setup Version**: 1.0  
**Last Updated**: 2026-04-30