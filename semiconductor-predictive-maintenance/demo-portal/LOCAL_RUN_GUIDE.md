# Local Run Guide for Demo Portal Prototype

## Goal

Run the first local prototype of the Maximo-like demo portal using seeded sample data.

This first runnable milestone does **not** require Kafka yet. It proves:
- the SQLite-backed issue record model works
- the dashboard renders
- the issue detail page renders
- the deep-link concept works
- the UI can be shown in a client demo

---

## 1. Go to the demo portal folder

```bash
cd /Users/connorwoods/Desktop/wxo-confluent-americas/semiconductor-predictive-maintenance/demo-portal
```

---

## 2. Create a Python 3.11 virtual environment

```bash
python3.11 -m venv .venv
```

If `python3.11` is not found, verify it is installed first.

---

## 3. Activate the virtual environment

```bash
source .venv/bin/activate
```

---

## 4. Upgrade pip

```bash
python -m pip install --upgrade pip
```

---

## 5. Install dependencies

```bash
pip install -r requirements.txt
```

---

## 6. Create the local env file

```bash
cp .env.example .env
```

For the first local UI run, you do not need to fill Kafka or WXO values yet.

---

## 7. Seed sample issue data

```bash
python -m shared.sample_data
```

Expected output:

```text
Seeded sample issue record PM-10001
```

This creates:
- local SQLite DB
- one sample predictive maintenance issue record
- one simulated SMS message
- one deep link

---

## 8. Start the Flask web app

```bash
python -m webapp.app
```

Expected output should include something like:

```text
* Running on http://127.0.0.1:5001
```

---

## 9. Open the dashboard

Open in browser:

```text
http://localhost:5001
```

Expected result:
- dashboard page loads
- record `PM-10001` appears in the work queue

---

## 10. Open the issue detail page

Click the record in the dashboard, or open directly:

```text
http://localhost:5001/issues/PM-10001
```

Expected result:
- issue detail page loads
- record summary appears
- diagnostics appear
- recommended actions appear
- simulated SMS message appears
- deep link appears
- technician assistant placeholder appears

---

## 11. What this proves

At this point, you have a runnable local prototype for:
- proactive issue record creation concept
- Maximo-like CMMS-style UI
- deep-link workflow
- technician-facing issue detail experience

This is the correct base before wiring in:
- live Kafka consumption
- real SMS
- technician Q&A

---

## 12. Next step after this works

Once the UI is confirmed working locally, the next step is to patch the package/import structure and runtime wiring so the notification consumer can create records automatically from:

- `fab.maintenance.agent.responses`

That will turn the seeded prototype into a live demo experience.

---

## 13. Stop the app

Press:

```bash
Ctrl+C
```

Deactivate the venv when done:

```bash
deactivate
```
