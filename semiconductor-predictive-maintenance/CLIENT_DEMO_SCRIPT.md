# Client-Facing Demo Script: Semiconductor Predictive Maintenance with Confluent + watsonx Orchestrate + Bob

## Purpose

This script is designed for a live client demonstration for a semiconductor manufacturing equipment and software supplier. It shows how Confluent, watsonx Orchestrate, and Bob work together to:

- stream equipment sensor data in real time
- detect anomalies before failure occurs
- proactively alert technicians before unscheduled downtime
- create a CMMS-style issue record automatically
- recommend the right maintenance action and downtime window
- give technicians immediate access to troubleshooting guidance and next steps through a technician Q&A agent

---

## 1. Demo Storyline

### Business story

"We are monitoring semiconductor manufacturing equipment in real time. Instead of waiting for a tool to fail and disrupt production, we continuously stream sensor data through Confluent, detect abnormal patterns with stream processing, and then use watsonx Orchestrate to generate technician-ready maintenance guidance. The result is earlier intervention, fewer unplanned outages, better downtime scheduling, and faster technician response."

### Technician story

"A technician does not want raw telemetry. They want to know: what happened, how urgent it is, what likely caused it, what they should inspect first, and what information they need right now. This demo shows that workflow from alert to action."

### Experience story

"This demo shows the full operational flow: live telemetry enters Kafka, anomalies are detected in motion, a technician receives a phone-style alert, a CMMS-style issue record is created automatically, and the technician can ask follow-up questions in natural language."

---

## 2. What the Audience Should See

The demo should prove six things:

1. **Real-time streaming telemetry is entering Kafka**
2. **An anomaly is detected proactively before a failure occurs**
3. **A technician receives a clear alert immediately**
4. **A CMMS-style issue record is created automatically**
5. **The technician can ask follow-up questions and get guided troubleshooting help**
6. **The entire flow is live, not a static mockup**

---

## 3. Recommended Demo Window Layout

Because you want to show both Kafka activity and the technician experience, use multiple windows at once.

### Browser windows

1. **Confluent Cloud Topics UI**
   - show `fab.equipment.sensor.events`
   - show `fab.maintenance.anomalies`
   - optionally show `fab.maintenance.agent.responses`

2. **Standalone phone view**
   - `http://localhost:5001/sms/phone`
   - ideally opened as a Chrome app window:
   ```bash
   open -na "Google Chrome" --args --app="http://localhost:5001/sms/phone"
   ```

3. **Regular Chrome window for the full portal**
   - `http://localhost:5001/`

### Terminal windows

- **Terminal 1** = maintenance alert consumer
- **Terminal 2** = producer
- **Terminal 3** = Flask portal
- **Terminal 4** = notification consumer
- **Terminal 5** = optional spare terminal for quick reruns or troubleshooting

---

## 4. Pre-Demo Reset Recommendation

For the cleanest live demo, start from an empty phone screen and then let notifications arrive in real time.

### Reset steps before the meeting or before the live run

1. stop all local Python processes if they are running
2. leave Flink running in Confluent Cloud
3. delete the local portal database so the phone starts empty

```bash
cd /Users/connorwoods/Desktop/wxo-confluent-americas/semiconductor-predictive-maintenance/demo-portal
rm -f demo_portal.db
```

Important:
- this clears local notifications, issue records, and chat history
- it does not delete Kafka topics
- it does not affect Flink
- it does not affect watsonx Orchestrate

---

## 5. Demo Startup Sequence

Follow this exact startup order.

### Step A: Start the portal first

- **Terminal 3**
  ```bash
  cd /Users/connorwoods/Desktop/wxo-confluent-americas/semiconductor-predictive-maintenance/demo-portal
  source .venv/bin/activate
  python -m webapp.app
  ```

### Step B: Open the phone and portal windows

- open the phone-only view:
  ```bash
  open -na "Google Chrome" --args --app="http://localhost:5001/sms/phone"
  ```

- open the full portal in regular Chrome:
  ```bash
  open -a "Google Chrome" "http://localhost:5001/"
  ```

At this point:
- the phone should be empty
- the portal should be running
- do not start the producer yet

### Step C: Start the notification consumer

- **Terminal 4**
  ```bash
  cd /Users/connorwoods/Desktop/wxo-confluent-americas/semiconductor-predictive-maintenance/demo-portal
  source .venv/bin/activate
  python notification-service/consumer.py
  ```

### Step D: Start the maintenance alert consumer

- **Terminal 1**
  ```bash
  cd /Users/connorwoods/Desktop/wxo-confluent-americas/semiconductor-predictive-maintenance/consumer-app
  source .venv/bin/activate
  python consume_maintenance_alerts_with_agent.py
  ```

### Step E: Prepare the producer but do not run it yet

- **Terminal 2**
  ```bash
  cd /Users/connorwoods/Desktop/wxo-confluent-americas/semiconductor-predictive-maintenance/consumer-app
  source .venv/bin/activate
  ```

---

## 6. Best Way to Show Kafka Data Live

To prove the data is really flowing through Kafka, use the Confluent Cloud Topics UI during the demo.

### Recommended topic tabs to keep open

1. `fab.equipment.sensor.events`
   - this proves raw telemetry is entering Kafka

2. `fab.maintenance.anomalies`
   - this proves Flink is detecting anomalies

3. `fab.maintenance.agent.responses`
   - this proves watsonx Orchestrate is enriching the anomaly and publishing the result

### Best presentation flow

When you replay events:
- first show `fab.equipment.sensor.events`
- then switch to `fab.maintenance.anomalies`
- then optionally show `fab.maintenance.agent.responses`
- while the phone window remains visible so the client sees the alert arrive

This is the strongest proof because it shows:
- raw event in Kafka
- anomaly event in Kafka
- enriched response in Kafka
- technician alert in the phone view

---

## 7. Suggested Live Demo Flow

## Opening

"Let me show you how this architecture helps semiconductor equipment teams move from reactive maintenance to predictive maintenance."

"I’m going to show you three things at once:
- live telemetry entering Kafka
- real-time anomaly detection and AI enrichment
- the technician experience that receives the alert"

---

## Step 1: Show the empty phone first

Point to the phone window.

Suggested narration:

"This is the technician-facing alert surface. Right now it is empty."

"As new anomalies are detected, notifications will appear here in real time."

---

## Step 2: Show the Kafka input topic before replay

Open the Confluent tab for:

- `fab.equipment.sensor.events`

Suggested narration:

"This topic is where raw equipment telemetry lands. These are the live sensor events coming from the semiconductor tools and subsystems."

---

## Step 3: Explain the operating context

"We are monitoring metrics such as vibration, pressure, RF power, and thermal behavior from semiconductor equipment."

"If one of those signals begins drifting outside its normal operating baseline, the stream processor detects it immediately."

---

## Step 4: Trigger the anomaly scenario

Now run the producer.

- **Terminal 2**
  ```bash
  python produce_equipment_events.py --csv-file ../setup/data/test_equipment_anomalies.csv
  ```

Suggested narration:

"I’m now sending a short stream of test equipment events that simulate real operating conditions and several emerging failure patterns."

---

## Step 5: Show raw telemetry entering Kafka

Return to the Confluent tab for:

- `fab.equipment.sensor.events`

Suggested narration:

"Here you can see the raw telemetry entering Kafka in real time."

"This proves the system is not working from a static file or a mock screen. The events are actually flowing through the streaming backbone."

---

## Step 6: Show anomaly detection in Kafka

Switch to the Confluent tab for:

- `fab.maintenance.anomalies`

Suggested narration:

"Now Flink has evaluated the incoming telemetry and identified abnormal patterns."

"This is where the system moves from raw telemetry to a meaningful maintenance anomaly."

---

## Step 7: Show the maintenance alert consumer output

Point to **Terminal 1**.

Suggested narration:

"This consumer is reading the anomaly topic and invoking watsonx Orchestrate to generate technician-ready maintenance guidance."

"As each anomaly arrives, the agent determines urgency, likely cause, and the recommended action path."

---

## Step 8: Show enriched responses in Kafka

Switch to the Confluent tab for:

- `fab.maintenance.agent.responses`

Suggested narration:

"This topic contains the enriched maintenance guidance after watsonx Orchestrate has reasoned over the anomaly."

"So now we have moved from telemetry, to anomaly, to technician-ready decision support."

---

## Step 9: Show the phone receiving the alert live

Point back to the phone window.

Suggested narration:

"Now the technician receives a proactive anomaly notification."

"This is not a human manually creating a ticket after the fact. The system is detecting the issue, reasoning over it, and pushing the alert forward automatically."

---

## Step 10: Show the notification consumer creating the issue record

Point to **Terminal 4**.

Suggested narration:

"This service consumes the enriched response topic and creates the technician-facing notification and issue record."

"This is the bridge from the event stream into the operational workflow."

---

## Step 11: Click the notification and open the full portal

Click a notification from the phone view so it opens the full portal in a separate browser window.

Suggested narration:

"With one click, the technician moves from the alert into the full issue record."

"What you are seeing here is a CMMS-style experience driven directly from the streaming and AI pipeline."

---

## Step 12: Show the issue record

On the issue detail page, point out:

- record ID
- tool and subsystem
- anomaly type
- urgency
- likely cause
- technician execution plan
- technician summary

Suggested narration:

"Instead of giving the technician raw telemetry, the system translates the anomaly into an operational issue record."

"It tells the technician what happened, how urgent it is, what likely caused it, and what they should do next."

---

## Step 13: Emphasize business value

"This reduces mean time to diagnose, helps avoid unscheduled downtime, and improves maintenance scheduling."

"For semiconductor operations, that means protecting tool availability, wafer quality, and throughput."

---

## Step 14: Show technician follow-up Q&A

Use the Technician Q&A panel on the issue detail page.

Example questions:

- "What should I inspect first on the vacuum pump?"
- "What parts are most likely failing?"
- "What should I tell remote engineering?"
- "What is the risk if we keep running for another hour?"
- "What evidence suggests this is bearing wear instead of a sensor issue?"

Suggested narration:

"Once the technician receives the alert, they can immediately ask follow-up questions in natural language."

"This reduces the time spent searching manuals, service notes, and tribal knowledge."

"If I want to prove this is really using watsonx Orchestrate, the portal also shows whether the answer came from the WXO technician agent."

---

## Step 15: Optional watsonx Orchestrate handoff

If desired, use the `Continue in watsonx Orchestrate` link from the issue page.

Suggested narration:

"If the technician wants to continue the conversation in the native watsonx Orchestrate experience, they can hand off from the portal into Orchestrate."

---

## Step 16: Close

"This is the combined value of Confluent and watsonx Orchestrate:
- real-time detection
- proactive alerting
- automatic issue creation
- guided technician action
- faster access to operational knowledge"

"This is how you move from reactive maintenance to predictive maintenance with a technician-centered workflow."

---

## 8. Exact Terminal Commands by Window

## Terminal 1 — maintenance alert consumer

```bash
cd /Users/connorwoods/Desktop/wxo-confluent-americas/semiconductor-predictive-maintenance/consumer-app
source .venv/bin/activate
python consume_maintenance_alerts_with_agent.py
```

## Terminal 2 — producer

```bash
cd /Users/connorwoods/Desktop/wxo-confluent-americas/semiconductor-predictive-maintenance/consumer-app
source .venv/bin/activate
python produce_equipment_events.py --csv-file ../setup/data/test_equipment_anomalies.csv
```

## Terminal 3 — Flask portal

```bash
cd /Users/connorwoods/Desktop/wxo-confluent-americas/semiconductor-predictive-maintenance/demo-portal
source .venv/bin/activate
python -m webapp.app
```

## Terminal 4 — notification consumer

```bash
cd /Users/connorwoods/Desktop/wxo-confluent-americas/semiconductor-predictive-maintenance/demo-portal
source .venv/bin/activate
python notification-service/consumer.py
```

## Terminal 5 — optional spare terminal

Use this for:
- rerunning browser open commands
- deleting `demo_portal.db`
- quick troubleshooting
- optional direct WXO tests

---

## 9. Best Demo Sequence for the Meeting

Use this exact sequence:

1. reset local portal DB
2. start Flask portal from **Terminal 3**
3. open empty phone view
4. start notification consumer from **Terminal 4**
5. start maintenance alert consumer from **Terminal 1**
6. show Kafka input topic in Confluent
7. replay anomaly events from **Terminal 2**
8. show raw telemetry entering Kafka
9. show anomaly topic updating
10. show enriched response topic updating
11. show phone receiving the alert
12. click the alert to open the full issue record
13. show technician execution plan
14. ask a follow-up question in the Technician Q&A panel
15. optionally continue into watsonx Orchestrate

This sequence is stronger than starting in the portal because it proves the event flow first and then shows the technician experience.

---

## 10. Suggested Technician Q&A Prompt Pattern

If you want a prepared question for the live demo, use:

```text
What should I inspect first on this subsystem, what evidence suggests the likely cause, and what should I communicate to remote engineering?
```

This usually produces a strong answer because it combines:
- immediate action
- reasoning
- escalation communication

---

## 11. Final Recommendation

For the strongest client presentation, use this sequence:

1. show the empty phone
2. show Kafka input topic
3. trigger anomaly events
4. show raw telemetry entering Kafka
5. show anomaly topic updating
6. show enriched response topic updating
7. show proactive phone alert generation
8. show automatic CMMS issue creation
9. show technician-ready recommendation
10. show technician follow-up Q&A

That gives you all four layers of value:

- operational intelligence
- live event streaming proof
- proactive technician workflow
- human decision support
