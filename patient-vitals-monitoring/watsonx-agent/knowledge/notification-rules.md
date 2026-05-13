# Care Team Notification Rules

## Overview
This document defines the rules for notifying care team members based on alert type, severity, and patient context. These rules ensure appropriate escalation and timely response to critical patient conditions.

---

## Notification Priority Levels

### STAT (Immediate)
- **Response Time**: < 5 minutes
- **Channels**: Pager + SMS
- **Acknowledgment**: Required within 2 minutes
- **Escalation**: If no response, escalate to supervisor

### URGENT
- **Response Time**: < 15 minutes
- **Channels**: Pager or SMS
- **Acknowledgment**: Required within 5 minutes
- **Escalation**: If no response, escalate to charge nurse

### ROUTINE
- **Response Time**: < 30 minutes
- **Channels**: EHR alert + Email
- **Acknowledgment**: Not required
- **Escalation**: None

---

## Role-Based Notification Matrix

### Attending Physician
**Notify for**:
- All CRITICAL alerts (STAT)
- HIGH alerts requiring medical decision (URGENT)
- Significant changes in patient status
- New diagnoses or complications

**Do NOT notify for**:
- MEDIUM alerts (unless trending worse)
- Expected post-operative changes
- Routine monitoring alerts

### Bedside Nurse
**Notify for**:
- All alerts (STAT, URGENT, ROUTINE)
- First responder for all patient changes
- Responsible for initial assessment and intervention

### Charge Nurse
**Notify for**:
- CRITICAL alerts (STAT) - concurrent with physician
- Multiple simultaneous alerts on unit
- Escalation if bedside nurse unavailable
- Resource allocation needs

### Specialist Consultants

#### Cardiologist
**Notify for**:
- Cardiac arrhythmias (AFib, VT, SVT)
- Acute MI or ischemia
- Heart failure exacerbation
- Hypertensive crisis with cardiac involvement

#### Pulmonologist/Respiratory Therapist
**Notify for**:
- Severe hypoxemia (SpO2 < 85%)
- Respiratory failure requiring intubation
- Ventilator management issues
- ARDS or severe pneumonia

#### Nephrologist
**Notify for**:
- Acute kidney injury with oliguria
- Severe electrolyte abnormalities
- Dialysis-related issues

#### Pharmacist
**Notify for**:
- Medication-related alerts
- Drug interactions
- Dose adjustments needed
- Antibiotic stewardship

---

## Alert Type-Specific Notifications

### TACHYCARDIA (HR > 120 bpm)

#### CRITICAL (HR > 140 or symptomatic)
**Primary**: Attending Physician (STAT)  
**Secondary**: Bedside Nurse (STAT)  
**Tertiary**: Charge Nurse (STAT)  
**Specialist**: Cardiologist (URGENT) if arrhythmia suspected

**Message Template**:
```
STAT: Patient [Name] ([MRN]) [Location]
CRITICAL TACHYCARDIA: HR [value] bpm
Baseline: [baseline] bpm ([deviation]% above)
Rhythm: [rhythm if known]
BP: [value] | SpO2: [value]
History: [relevant diagnoses]
Action Required: Immediate assessment and ECG
```

#### HIGH (HR 120-140)
**Primary**: Bedside Nurse (URGENT)  
**Secondary**: Attending Physician (URGENT)

### BRADYCARDIA (HR < 40 bpm)

#### CRITICAL
**Primary**: Attending Physician (STAT)  
**Secondary**: Bedside Nurse (STAT)  
**Tertiary**: Charge Nurse (STAT)  
**Specialist**: Cardiologist (URGENT)

**Message Template**:
```
STAT: Patient [Name] ([MRN]) [Location]
CRITICAL BRADYCARDIA: HR [value] bpm
Baseline: [baseline] bpm
Symptomatic: [Yes/No]
BP: [value] | Mental Status: [status]
Medications: [beta-blockers, CCB, etc.]
Action Required: Immediate assessment, ECG, consider atropine/pacing
```

### HYPOXEMIA (SpO2 < 90%)

#### CRITICAL (SpO2 < 85%)
**Primary**: Attending Physician (STAT)  
**Secondary**: Bedside Nurse (STAT)  
**Tertiary**: Respiratory Therapist (STAT)  
**Specialist**: Pulmonologist (URGENT)

**Message Template**:
```
STAT: Patient [Name] ([MRN]) [Location]
CRITICAL HYPOXEMIA: SpO2 [value]% on [FiO2]%
Baseline: [baseline]%
RR: [value] | Work of breathing: [assessment]
Lung sounds: [findings]
Diagnosis: [pneumonia, ARDS, etc.]
Action Required: Increase O2, assess airway, prepare for intubation
```

#### HIGH (SpO2 85-90%)
**Primary**: Bedside Nurse (URGENT)  
**Secondary**: Respiratory Therapist (URGENT)  
**Tertiary**: Attending Physician (URGENT)

### HYPERTENSIVE CRISIS (SBP > 180 mmHg)

#### CRITICAL (with symptoms or SBP > 200)
**Primary**: Attending Physician (STAT)  
**Secondary**: Bedside Nurse (STAT)  
**Specialist**: Cardiologist (URGENT) if chest pain/MI suspected

**Message Template**:
```
STAT: Patient [Name] ([MRN]) [Location]
HYPERTENSIVE CRISIS: BP [systolic]/[diastolic] mmHg
Baseline: [baseline] mmHg
Symptoms: [headache, vision changes, chest pain, etc.]
End-organ damage: [Yes/No - specify]
Medications: [current antihypertensives]
Action Required: IV antihypertensive, assess for end-organ damage
```

### HYPOTENSION (SBP < 90 or MAP < 65 mmHg)

#### CRITICAL
**Primary**: Attending Physician (STAT)  
**Secondary**: Bedside Nurse (STAT)  
**Tertiary**: Charge Nurse (STAT)

**Message Template**:
```
STAT: Patient [Name] ([MRN]) [Location]
CRITICAL HYPOTENSION: BP [systolic]/[diastolic] mmHg (MAP [value])
Baseline: [baseline] mmHg
Perfusion: [skin, urine output, mental status]
Suspected cause: [hypovolemia, sepsis, cardiogenic]
Lactate: [value] | Recent fluids: [volume]
Action Required: Fluid resuscitation, assess for shock, consider vasopressors
```

### FEVER (Temp > 39°C)

#### HIGH
**Primary**: Bedside Nurse (URGENT)  
**Secondary**: Attending Physician (URGENT)  
**Specialist**: Infectious Disease (ROUTINE) if persistent

**Message Template**:
```
URGENT: Patient [Name] ([MRN]) [Location]
HIGH FEVER: Temperature [value]°C
Baseline: [baseline]°C
Suspected source: [respiratory, urinary, surgical site, etc.]
WBC: [value] | Recent antibiotics: [list]
Cultures: [pending/obtained]
Action Required: Antipyretics, obtain cultures, consider antibiotics
```

---

## Multi-Alert Scenarios

### Two or More Simultaneous CRITICAL Alerts
**Additional Notifications**:
- Medical Director (STAT)
- Rapid Response Team (STAT)
- ICU Fellow (if available) (STAT)

**Message Template**:
```
STAT - MULTIPLE CRITICAL ALERTS
Patient [Name] ([MRN]) [Location]
Alerts:
1. [Alert type]: [details]
2. [Alert type]: [details]
Baseline comparison: [summary]
Trend: [deteriorating/stable]
Action Required: Immediate comprehensive assessment, consider code team standby
```

### Trending Deterioration (3+ alerts in 1 hour)
**Additional Notifications**:
- Charge Nurse (URGENT)
- Attending Physician (URGENT) if not already notified
- Consider Rapid Response Team activation

---

## Time-Based Notification Rules

### Night Shift (11 PM - 7 AM)
- **CRITICAL alerts**: Notify attending immediately (no delay)
- **HIGH alerts**: Notify on-call physician
- **ROUTINE alerts**: Queue for morning rounds unless urgent

### Weekends/Holidays
- **CRITICAL alerts**: Notify on-call attending (STAT)
- **HIGH alerts**: Notify on-call physician (URGENT)
- Ensure backup coverage identified

### During Procedures
- **CRITICAL alerts**: Interrupt procedure if patient-related
- **HIGH alerts**: Notify charge nurse to assess urgency
- **ROUTINE alerts**: Hold until procedure complete

---

## Escalation Pathways

### Level 1: Initial Response (0-5 minutes)
- Bedside nurse assesses patient
- Implements standing orders if applicable
- Notifies physician per protocol

### Level 2: Physician Response (5-15 minutes)
- Attending or on-call physician evaluates
- Orders interventions
- Determines need for specialist consultation

### Level 3: Specialist Consultation (15-30 minutes)
- Specialist evaluates if indicated
- Provides recommendations
- May assume care if appropriate

### Level 4: Rapid Response/Code Team (if deteriorating)
- Activate if patient not responding to interventions
- Multidisciplinary team response
- Consider ICU transfer if not already in ICU

---

## Special Populations

### Post-Operative Patients (< 24 hours)
**Additional Notifications**:
- Surgical team (URGENT for any CRITICAL alert)
- Anesthesia (URGENT for respiratory/cardiac alerts)

### Transplant Patients
**Additional Notifications**:
- Transplant coordinator (URGENT)
- Transplant surgeon (STAT for CRITICAL alerts)

### Oncology Patients
**Additional Notifications**:
- Oncologist (URGENT)
- Consider neutropenic precautions

### Pregnant Patients
**Additional Notifications**:
- OB/GYN on-call (STAT)
- NICU team if delivery imminent

---

## Notification Channels

### Pager
- **Use for**: STAT and URGENT alerts
- **Format**: Numeric code + callback number
- **Codes**:
  - 911: STAT - Life-threatening
  - 411: URGENT - Needs attention
  - 211: ROUTINE - FYI

### SMS/Text
- **Use for**: STAT alerts (concurrent with pager)
- **Format**: Brief message with patient ID and alert type
- **Character limit**: 160 characters

### EHR Alert
- **Use for**: ROUTINE alerts, documentation
- **Format**: Structured alert in patient chart
- **Persistence**: Remains until acknowledged

### Phone Call
- **Use for**: STAT alerts if no pager response in 2 minutes
- **Format**: Direct conversation with details
- **Documentation**: Log call in chart

### Email
- **Use for**: ROUTINE alerts, summaries
- **Format**: Detailed message with context
- **Timing**: Not for time-sensitive alerts

---

## Acknowledgment and Documentation

### Required Acknowledgments
- **STAT alerts**: Within 2 minutes
- **URGENT alerts**: Within 5 minutes
- **ROUTINE alerts**: Within 30 minutes

### Documentation Requirements
- Time alert generated
- Time notification sent
- Time acknowledgment received
- Actions taken
- Patient response to interventions

### Audit Trail
- All notifications logged in system
- Response times tracked
- Escalations documented
- Used for quality improvement

---

## Quality Metrics

### Response Time Targets
- **STAT**: 95% acknowledged < 2 minutes
- **URGENT**: 95% acknowledged < 5 minutes
- **ROUTINE**: 90% acknowledged < 30 minutes

### Alert Fatigue Prevention
- Suppress duplicate alerts within 15 minutes
- Bundle related alerts when appropriate
- Adjust thresholds based on patient baseline
- Regular review of alert appropriateness

---

## Contact Information Template

```
PATIENT: [Name] ([MRN])
LOCATION: [Unit]-[Room]-[Bed]

PRIMARY TEAM:
- Attending: [Name] - Pager: [####] - Cell: [###-###-####]
- Resident: [Name] - Pager: [####]
- Nurse: [Name] - Extension: [####]

SPECIALISTS:
- Cardiology: [Name] - Pager: [####]
- Pulmonology: [Name] - Pager: [####]
- [Other]: [Name] - Pager: [####]

CHARGE NURSE: [Name] - Extension: [####]
RAPID RESPONSE: Dial [####]
CODE BLUE: Dial [####]
```

---

**Document Version**: 1.0  
**Last Updated**: 2026-04-30  
**Review Frequency**: Quarterly  
**Compliance**: HIPAA, Joint Commission Standards