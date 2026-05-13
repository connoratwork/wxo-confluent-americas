# Medical Intervention Guidelines for ICU Vitals Alerts

## Overview
This document provides evidence-based intervention guidelines for common ICU vitals alerts. These guidelines help the watsonx Orchestrate agent recommend appropriate clinical actions based on alert type and patient context.

---

## TACHYCARDIA (Heart Rate > 120 bpm)

### Immediate Assessment
1. **Check patient status**: Conscious, responsive, symptomatic?
2. **Obtain 12-lead ECG**: Rule out arrhythmia (AFib, SVT, VT)
3. **Assess hemodynamic stability**: Blood pressure, perfusion
4. **Review telemetry**: Rhythm analysis

### Common Causes
- Atrial fibrillation with rapid ventricular response
- Supraventricular tachycardia (SVT)
- Ventricular tachycardia
- Sinus tachycardia (pain, fever, hypovolemia, anxiety)
- Sepsis
- Pulmonary embolism
- Medication effect (vasopressors, bronchodilators)

### Interventions by Cause

#### Sinus Tachycardia
1. Identify and treat underlying cause
2. Pain management if indicated
3. Fluid resuscitation if hypovolemic
4. Antipyretics for fever
5. Anxiolytics if appropriate

#### Atrial Fibrillation with RVR
1. Rate control: Beta-blocker or calcium channel blocker
2. Consider anticoagulation (CHADS2-VASc score)
3. Cardiology consult for rhythm control vs rate control
4. Monitor for hemodynamic instability

#### SVT
1. Vagal maneuvers if stable
2. Adenosine 6mg IV push (if no contraindications)
3. Consider beta-blocker or calcium channel blocker
4. Cardiology consult if recurrent

#### Ventricular Tachycardia
1. **If pulseless**: Immediate defibrillation (ACLS protocol)
2. **If stable**: Amiodarone or lidocaine
3. Cardiology consult STAT
4. Correct electrolytes (K+, Mg2+)

### Medications to Review
- Beta-blockers: Check compliance and dosing
- Vasopressors: Consider dose reduction if appropriate
- Stimulants: Discontinue if possible

---

## BRADYCARDIA (Heart Rate < 40 bpm)

### Immediate Assessment
1. **Check patient status**: Symptomatic (dizziness, syncope, chest pain)?
2. **Obtain 12-lead ECG**: Identify heart block, rhythm
3. **Assess hemodynamic stability**: Blood pressure, perfusion
4. **Review medications**: Beta-blockers, calcium channel blockers, digoxin

### Common Causes
- Sinus bradycardia
- First-degree AV block
- Second-degree AV block (Mobitz I or II)
- Third-degree (complete) heart block
- Medication effect
- Vagal response
- Hypothermia
- Increased intracranial pressure

### Interventions

#### Symptomatic Bradycardia
1. **Atropine 0.5mg IV** (may repeat up to 3mg total)
2. **Transcutaneous pacing** if atropine ineffective
3. **Dopamine or epinephrine infusion** if pacing unavailable
4. Cardiology consult for transvenous pacing

#### Asymptomatic Bradycardia
1. Monitor closely
2. Review and hold rate-lowering medications
3. Correct reversible causes (hypothermia, electrolytes)
4. Cardiology consult if high-degree AV block

### Medications to Review
- Beta-blockers: Hold or reduce dose
- Calcium channel blockers: Hold or reduce dose
- Digoxin: Check level, hold if toxic
- Amiodarone: Consider dose adjustment

---

## HYPOXEMIA (SpO2 < 90%)

### Immediate Assessment
1. **Increase FiO2**: Titrate to SpO2 > 90%
2. **Assess airway**: Patent, protected?
3. **Assess breathing**: Rate, depth, work of breathing
4. **Auscultate lungs**: Wheezing, crackles, decreased sounds
5. **Check ventilator settings** (if mechanically ventilated)

### Common Causes
- Pneumonia
- Pulmonary edema
- ARDS
- Pulmonary embolism
- Pneumothorax
- Atelectasis
- Mucus plugging
- Bronchospasm

### Interventions

#### Immediate Actions
1. **Increase oxygen delivery**
   - Nasal cannula → Face mask → Non-rebreather
   - Consider high-flow nasal cannula
   - Prepare for intubation if worsening

2. **Position patient**
   - Elevate head of bed 30-45 degrees
   - Consider prone positioning (if ARDS)

3. **Suction airway** if secretions present

4. **Bronchodilators** if wheezing (albuterol, ipratropium)

#### Diagnostic Workup
1. **Chest X-ray**: Identify infiltrates, effusion, pneumothorax
2. **ABG**: Assess oxygenation and ventilation
3. **Labs**: CBC, BNP, troponin, D-dimer
4. **CT chest** if PE suspected

#### Specific Treatments
- **Pneumonia**: Antibiotics, respiratory support
- **Pulmonary edema**: Diuretics, vasodilators, CPAP/BiPAP
- **PE**: Anticoagulation, consider thrombolytics
- **Pneumothorax**: Chest tube placement
- **ARDS**: Lung-protective ventilation, prone positioning

### Escalation Criteria
- SpO2 < 88% despite 100% FiO2
- Increasing work of breathing
- Altered mental status
- Hemodynamic instability
→ **Prepare for intubation**

---

## HYPERTENSIVE CRISIS (Systolic BP > 180 mmHg)

### Immediate Assessment
1. **Verify reading**: Repeat BP, check cuff size
2. **Assess for end-organ damage**:
   - Neurological: Headache, vision changes, altered mental status
   - Cardiac: Chest pain, dyspnea, pulmonary edema
   - Renal: Decreased urine output, elevated creatinine
3. **Obtain ECG**: Rule out MI
4. **Fundoscopic exam**: Papilledema, hemorrhages

### Classification

#### Hypertensive Emergency
- BP > 180/120 mmHg WITH end-organ damage
- Requires immediate BP reduction (within 1 hour)
- ICU admission

#### Hypertensive Urgency
- BP > 180/120 mmHg WITHOUT end-organ damage
- Gradual BP reduction over 24-48 hours
- Can manage on floor with close monitoring

### Interventions

#### Hypertensive Emergency
**Target**: Reduce MAP by 10-20% in first hour, then 5-15% over next 23 hours

**IV Medications**:
1. **Labetalol** 10-20mg IV push, then infusion
2. **Nicardipine** 5mg/hr IV infusion, titrate
3. **Hydralazine** 10-20mg IV (pregnancy)
4. **Nitroprusside** (last resort, ICU only)

**Specific Conditions**:
- **Aortic dissection**: Beta-blocker first, then vasodilator
- **Acute MI**: Beta-blocker, nitroglycerin
- **Stroke**: Permissive hypertension unless BP > 220/120
- **Eclampsia**: Magnesium sulfate, hydralazine

#### Hypertensive Urgency
1. Resume or optimize oral antihypertensives
2. Add additional agent if needed
3. Monitor BP every 15-30 minutes initially
4. Gradual reduction over 24-48 hours

### Medications to Review
- Antihypertensives: Check compliance
- NSAIDs: Discontinue if possible
- Decongestants: Discontinue
- Stimulants: Discontinue

---

## HYPOTENSION (Systolic BP < 90 mmHg or MAP < 65 mmHg)

### Immediate Assessment
1. **Check patient status**: Conscious, perfusion (skin, urine output)
2. **Assess volume status**: JVP, lung sounds, edema
3. **Review medications**: Recent antihypertensives, sedatives
4. **Check for bleeding**: Surgical sites, drains, GI

### Common Causes
- Hypovolemia (bleeding, dehydration)
- Sepsis/septic shock
- Cardiogenic shock
- Medication effect
- Anaphylaxis
- Adrenal insufficiency

### Interventions

#### Immediate Actions
1. **Fluid resuscitation**
   - 500-1000mL crystalloid bolus
   - Reassess after each bolus
   - Monitor for fluid overload

2. **Trendelenburg position** (if appropriate)

3. **Hold antihypertensives and sedatives**

4. **Obtain labs**
   - CBC, lactate, BMP
   - Blood cultures if sepsis suspected
   - Cortisol if adrenal insufficiency suspected

#### Vasopressor Support (if fluid-refractory)
**Target MAP ≥ 65 mmHg**

1. **Norepinephrine** (first-line)
   - Start 0.05-0.1 mcg/kg/min
   - Titrate to effect

2. **Vasopressin** (adjunct)
   - 0.03-0.04 units/min (fixed dose)

3. **Epinephrine** (if refractory)
   - Start 0.05-0.2 mcg/kg/min

4. **Phenylephrine** (if tachycardia concern)
   - Start 0.5-1 mcg/kg/min

#### Specific Treatments
- **Septic shock**: Antibiotics within 1 hour, source control
- **Cardiogenic shock**: Inotropes (dobutamine), consider mechanical support
- **Anaphylaxis**: Epinephrine 0.3-0.5mg IM, antihistamines, steroids
- **Adrenal crisis**: Hydrocortisone 100mg IV

### Monitoring
- Continuous BP monitoring (arterial line if on vasopressors)
- Urine output (goal > 0.5 mL/kg/hr)
- Lactate clearance
- Central venous pressure (if central line)

---

## FEVER (Temperature > 39°C)

### Immediate Assessment
1. **Assess for infection source**
   - Respiratory: Cough, sputum, infiltrate
   - Urinary: Dysuria, CVA tenderness
   - Surgical site: Erythema, drainage
   - Catheter-related: Line sites
   - Abdominal: Pain, peritoneal signs

2. **Check for non-infectious causes**
   - Drug fever
   - Transfusion reaction
   - Malignant hyperthermia
   - Neuroleptic malignant syndrome

### Interventions

#### Immediate Actions
1. **Antipyretics**
   - Acetaminophen 650-1000mg PO/PR
   - Ibuprofen 400-600mg PO (if no contraindications)

2. **Cooling measures** (if > 40°C)
   - Remove blankets
   - Cooling blanket
   - Ice packs to groin/axilla

3. **Obtain cultures BEFORE antibiotics**
   - Blood cultures x2 (different sites)
   - Urine culture
   - Sputum culture
   - Wound culture if applicable

4. **Diagnostic workup**
   - CBC with differential
   - Urinalysis
   - Chest X-ray
   - Consider CT if source unclear

#### Antibiotic Therapy
**If sepsis suspected**: Start empiric antibiotics within 1 hour

**Empiric Coverage** (adjust based on local antibiogram):
- **Community-acquired**: Ceftriaxone + azithromycin
- **Hospital-acquired**: Piperacillin-tazobactam or meropenem
- **MRSA risk**: Add vancomycin
- **Fungal risk**: Consider fluconazole or echinocandin

**De-escalate** based on culture results

### Special Considerations
- **Neutropenic fever**: Immediate broad-spectrum antibiotics
- **Post-operative fever**: Consider atelectasis, DVT, infection
- **Central line**: Consider line removal if CLABSI

---

## RESPIRATORY DISTRESS (RR > 30 or < 8 breaths/min)

### Tachypnea (RR > 30)

#### Immediate Assessment
1. **Assess work of breathing**: Accessory muscles, retractions
2. **Auscultate lungs**: Wheezing, crackles, decreased sounds
3. **Check oxygen saturation**
4. **Assess mental status**

#### Common Causes
- Hypoxemia
- Metabolic acidosis
- Pain
- Anxiety
- Pulmonary embolism
- Pneumonia
- Pulmonary edema

#### Interventions
1. **Increase oxygen** as needed
2. **Treat underlying cause**
3. **Consider non-invasive ventilation** (CPAP/BiPAP)
4. **Prepare for intubation** if worsening

### Bradypnea (RR < 8)

#### Immediate Assessment
1. **Check responsiveness**: Arousable?
2. **Assess airway patency**
3. **Check oxygen saturation**
4. **Review medications**: Opioids, sedatives

#### Common Causes
- Opioid overdose
- Over-sedation
- Neurological event (stroke, increased ICP)
- Metabolic alkalosis

#### Interventions
1. **Stimulate patient**: Verbal, tactile
2. **Naloxone** if opioid suspected (0.4mg IV, may repeat)
3. **Bag-mask ventilation** if inadequate
4. **Prepare for intubation** if not improving
5. **Hold sedatives/opioids**

---

## General Principles

### Always Consider
1. **Patient's baseline**: Compare to historical vitals
2. **Trending**: Is this acute or gradual?
3. **Multiple abnormalities**: Suggests systemic process
4. **Medication effects**: Recent changes or interactions
5. **Comorbidities**: Chronic conditions affecting interpretation

### Communication
1. **Notify physician** per alert severity
2. **Document** interventions and response
3. **Update care team** on patient status
4. **Escalate** if not responding to initial interventions

### Safety
1. **Stay with unstable patient**
2. **Call for help** early
3. **Prepare for worst-case** (code cart, intubation equipment)
4. **Continuous monitoring** until stable

---

**Document Version**: 1.0  
**Last Updated**: 2026-04-30  
**Review Frequency**: Quarterly  
**References**: ACLS Guidelines, SCCM Guidelines, UpToDate