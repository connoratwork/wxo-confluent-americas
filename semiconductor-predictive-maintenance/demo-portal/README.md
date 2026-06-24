# Demo Portal and Notification Service Skeleton

This folder contains the implementation skeleton for the client-facing experience layer that sits on top of the working predictive maintenance pipeline.

## Goal

Extend the existing workflow so that when an anomaly is detected and enriched by watsonx Orchestrate:

1. a CMMS-style issue record is created automatically
2. a technician receives an SMS notification with a deep link
3. the technician opens a Maximo-like dashboard / record page
4. the technician can review the issue and ask follow-up questions

## Recommended Architecture

### Existing working pipeline

- `fab.equipment.sensor.events`
- `fab.maintenance.anomalies`
- `fab.maintenance.agent.responses`

### New experience layer

- `notification-service/`
  - consumes `fab.maintenance.agent.responses`
  - creates local issue records
  - generates deep links
  - sends SMS or simulated SMS
- `webapp/`
  - Maximo-like CMMS-style UI
  - issue list page
  - issue detail page
  - technician chat panel
- `shared/`
  - common models and storage helpers

## Initial Build Scope

This skeleton is designed to support the following phases:

### Phase 1
- local record creation
- local SQLite storage
- Maximo-like issue list and detail pages
- simulated SMS log
- deep links into issue detail pages

### Phase 2
- real SMS via Twilio
- technician Q&A endpoint
- second watsonx Orchestrate conversational agent

### Phase 3
- richer workflow actions
- acknowledge / assign / dispatch
- optional CMMS integration

## Proposed Folder Structure

```text
demo-portal/
  README.md
  requirements.txt
  .env.example
  notification-service/
    README.md
    consumer.py
    record_builder.py
    sms_sender.py
    config.py
  webapp/
    README.md
    app.py
    templates/
      base.html
      dashboard.html
      issue_detail.html
    static/
      css/
        styles.css
      js/
        issue_detail.js
  shared/
    __init__.py
    db.py
    models.py
    sample_data.py
```

## Record Model Concept

Each enriched maintenance response should become a CMMS-style issue record with fields such as:

- record ID
- status
- priority
- tool ID
- chamber ID
- subsystem ID
- anomaly type
- urgency
- likely cause
- downtime recommendation
- escalation required
- technician summary
- created timestamp
- source topic / alert ID

## Deep Link Concept

Each created record should have a URL like:

```text
http://localhost:5001/issues/PM-10027
```

That URL can be embedded in:
- SMS
- simulated SMS log
- email simulation
- Slack / Teams simulation

## Maximo-Like UI Guidance

The UI should be inspired by a CMMS work-order experience, not presented as actual Maximo unless integrated with Maximo.

Recommended visual patterns:
- dark blue header
- left navigation
- record summary panel
- tabs or sections for:
  - Details
  - Diagnostics
  - Recommended Actions
  - Technician Chat

## Technician Q&A Plan

The issue detail page should eventually include a chat panel that sends:
- the selected issue record context
- the latest enriched maintenance response
- the technician’s natural language question

to a second conversational agent such as:

- `Semiconductor_Technician_Assistant`

## First Build Objective

The first implementation milestone should be:

1. create local issue records from `fab.maintenance.agent.responses`
2. store them in SQLite
3. render them in a Maximo-like dashboard
4. generate a simulated SMS with a deep link to the issue detail page

Once that works, add technician Q&A.
