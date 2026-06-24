# Runnable Prototype Plan

## Objective

Patch the current `demo-portal/` skeleton into a runnable local prototype that can:

1. seed a sample predictive maintenance issue record
2. launch a Maximo-like Flask web UI
3. display a dashboard of issue records
4. open a deep-linked issue detail page
5. prepare for the next step of consuming real Kafka messages from `fab.maintenance.agent.responses`

## What must be fixed first

The current skeleton needs these changes to become runnable:

### 1. Package structure
Add package markers so imports resolve cleanly:
- `demo-portal/shared/__init__.py`
- `demo-portal/notification-service/__init__.py`
- `demo-portal/webapp/__init__.py`

### 2. Import strategy
Current files use imports like:
- `from shared.db import ...`
- `from config import ...`

These should be made runnable from the `demo-portal/` root by using a consistent import path strategy.

### 3. Local startup instructions
Add commands for:
- creating a venv
- installing requirements
- copying `.env.example` to `.env`
- seeding sample data
- launching Flask

### 4. Optional Kafka consumer readiness
The notification consumer should remain present, but the first runnable milestone should focus on:
- seeded sample data
- local UI rendering

## Recommended run sequence

From `semiconductor-predictive-maintenance/demo-portal`:

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
python -m shared.sample_data
python -m webapp.app
```

Then open:

```text
http://localhost:5001
```

## Expected first success criteria

- dashboard loads
- seeded record `PM-10001` appears
- clicking the record opens `/issues/PM-10001`
- issue detail page shows:
  - likely cause
  - downtime recommendation
  - technician summary
  - simulated SMS message
  - deep link

## Next step after runnable UI

Once the UI is running locally, patch the notification consumer so it can:
- consume from `fab.maintenance.agent.responses`
- create records automatically
- populate the dashboard with live records
