# Clinical Thresholds and Alert Classification

## Overview
This document defines the clinical thresholds used for ICU patient monitoring and alert classification. These thresholds are based on standard medical guidelines and are used by the watsonx Orchestrate agent to assess alert severity and recommend interventions.

---

## Vital Sign Normal Ranges (Adults)

### Heart Rate
- **Normal Range**: 60-100 bpm
- **Bradycardia**: < 60 bpm
- **Tachycardia**: > 100 bpm
- **Critical Low**: < 40 bpm
- **Critical High**: > 120 bpm

**Clinical Significance**:
- Bradycardia < 40 bpm may indicate heart block, medication effect, or vagal response
- Tachycardia > 120 bpm may indicate sepsis, hypovolemia, pain, anxiety, or arrhythmia

### Oxygen Saturation (SpO2)
- **Normal Range**: 95-100%
- **Mild Hypoxemia**: 90-94%
- **Moderate Hypoxemia**: 85-89%
- **Severe Hypoxemia**: < 85%
- **Critical**: < 90%

**Clinical Significance**:
- SpO2 < 90% indicates inadequate oxygenation requiring immediate intervention
- Consider FiO2 level when interpreting - low SpO2 on high FiO2 is more concerning
- Chronic lung disease patients may have lower baseline SpO2

### Blood Pressure
#### Systolic BP
- **Normal Range**: 90-140 mmHg
- **Hypotension**: < 90 mmHg
- **Severe Hypotension**: < 70 mmHg
- **Hypertension**: 140-180 mmHg
- **Hypertensive Crisis**: > 180 mmHg

#### Diastolic BP
- **Normal Range**: 60-90 mmHg
- **Hypotension**: < 60 mmHg
- **Hypertension**: 90-110 mmHg
- **Critical High**: > 110 mmHg

#### Mean Arterial Pressure (MAP)
- **Target Range**: 65-100 mmHg
- **Critical Low**: < 65 mmHg (inadequate organ perfusion)

**Clinical Significance**:
- MAP < 65 mmHg indicates inadequate tissue perfusion
- Hypertensive crisis > 180/110 mmHg requires immediate treatment to prevent end-organ damage
- Consider patient's baseline BP - chronic hypertension patients may tolerate higher pressures

### Temperature
- **Normal Range**: 36.5-37.5°C (97.7-99.5°F)
- **Hypothermia**: < 35°C (95°F)
- **Mild Fever**: 37.6-38.5°C (99.7-101.3°F)
- **Moderate Fever**: 38.6-39.0°C (101.5-102.2°F)
- **High Fever**: > 39°C (102.2°F)
- **Hyperthermia**: > 40°C (104°F)

**Clinical Significance**:
- Hypothermia < 35°C may indicate sepsis, exposure, or metabolic disorder
- Fever > 39°C in ICU patients often indicates infection requiring investigation
- Consider measurement site (oral, rectal, axillary, core)

### Respiratory Rate
- **Normal Range**: 12-20 breaths/min
- **Bradypnea**: < 12 breaths/min
- **Tachypnea**: > 20 breaths/min
- **Critical Low**: < 8 breaths/min
- **Critical High**: > 30 breaths/min

**Clinical Significance**:
- Bradypnea < 8 may indicate respiratory depression (opioids, neurological)
- Tachypnea > 30 may indicate respiratory distress, pain, anxiety, or metabolic acidosis
- Consider ventilation mode for mechanically ventilated patients

### End-Tidal CO2 (ETCO2)
- **Normal Range**: 35-45 mmHg
- **Hypocapnia**: < 35 mmHg
- **Hypercapnia**: > 45 mmHg
- **Critical Low**: < 30 mmHg
- **Critical High**: > 50 mmHg

**Clinical Significance**:
- Low ETCO2 may indicate hyperventilation or decreased cardiac output
- High ETCO2 may indicate hypoventilation or increased CO2 production

---

## Alert Severity Classification

### CRITICAL Alerts
**Criteria**: Immediate life-threatening conditions requiring STAT intervention

**Conditions**:
- Heart Rate < 40 or > 120 bpm
- SpO2 < 90%
- Systolic BP < 90 or > 180 mmHg
- Diastolic BP < 60 or > 110 mmHg
- MAP < 65 mmHg
- Respiratory Rate < 8 or > 30 breaths/min
- Temperature < 35°C or > 40°C

**Response Time**: Immediate (< 5 minutes)
**Notification**: STAT page to physician and charge nurse

### HIGH Alerts
**Criteria**: Potentially serious conditions requiring urgent attention

**Conditions**:
- Heart Rate < 50 or > 110 bpm
- SpO2 90-94%
- Systolic BP 140-180 mmHg
- Temperature 35-36°C or 39-40°C
- Respiratory Rate 8-10 or 25-30 breaths/min

**Response Time**: Urgent (< 15 minutes)
**Notification**: Page to physician and bedside nurse

### MEDIUM Alerts
**Criteria**: Abnormal but not immediately dangerous

**Conditions**:
- Heart Rate 50-60 or 100-110 bpm
- SpO2 94-95%
- Mild fever 37.6-39°C
- Respiratory Rate 10-12 or 20-25 breaths/min

**Response Time**: Routine (< 30 minutes)
**Notification**: EHR alert to care team

---

## Age-Specific Considerations

### Pediatric Patients (< 18 years)
- Heart rate normal ranges vary by age
- Higher baseline respiratory rates
- Lower baseline blood pressure
- Consult pediatric-specific guidelines

### Geriatric Patients (> 65 years)
- May have lower baseline heart rate (especially on beta-blockers)
- Chronic conditions may affect baseline vitals
- Higher risk for adverse outcomes from abnormal vitals
- Consider baseline function and comorbidities

---

## Special Populations

### Pregnant Patients
- Slightly elevated heart rate is normal
- Lower blood pressure in 2nd trimester
- Increased respiratory rate
- Consult obstetric guidelines

### Post-Surgical Patients
- Pain may cause tachycardia and hypertension
- Anesthesia effects may cause bradycardia and hypotension
- Consider surgical procedure and expected recovery

### Septic Patients
- Early sepsis: tachycardia, tachypnea, fever
- Late sepsis: hypotension, hypothermia, altered mental status
- Use qSOFA criteria for sepsis screening

---

## Medication Considerations

### Beta-Blockers
- May mask tachycardia response to stress/infection
- Can cause bradycardia
- Adjust heart rate thresholds accordingly

### Vasopressors/Inotropes
- Titrated to maintain MAP > 65 mmHg
- May cause tachycardia
- Monitor for arrhythmias

### Opioids/Sedatives
- Can cause respiratory depression
- May lower heart rate and blood pressure
- Monitor closely for over-sedation

### Antipyretics
- May mask fever response to infection
- Consider timing of last dose when interpreting temperature

---

## Trending and Patterns

### Concerning Trends
- **Progressive deterioration**: Gradual worsening over hours
- **Sudden changes**: Abrupt deviation from baseline
- **Multiple abnormalities**: Two or more vital signs abnormal simultaneously
- **Failure to respond**: No improvement despite interventions

### Baseline Comparison
- Compare current vitals to patient's 24-hour baseline
- Deviation > 20% from baseline warrants investigation
- Consider patient's chronic conditions and medications

---

## References
- American Heart Association Guidelines
- Society of Critical Care Medicine (SCCM) Guidelines
- National Early Warning Score (NEWS2)
- Modified Early Warning Score (MEWS)

---

**Document Version**: 1.0  
**Last Updated**: 2026-04-30  
**Review Frequency**: Quarterly