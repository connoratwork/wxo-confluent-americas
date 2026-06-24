# Notification Service Skeleton

This service will consume enriched maintenance responses from:

- `fab.maintenance.agent.responses`

It will then:

1. create a CMMS-style issue record in SQLite
2. generate a deep link to the issue detail page
3. send an SMS notification or simulate one
4. prepare the data for the Maximo-like demo portal

## Planned Files

- `consumer.py`
  - Kafka consumer for enriched responses
- `record_builder.py`
  - maps agent response payloads into issue records
- `sms_sender.py`
  - simulated SMS now, Twilio later
- `config.py`
  - environment loading and config helpers

## First Milestone

The first milestone is to consume a message from `fab.maintenance.agent.responses` and create a local issue record such as:

- `PM-10027`

with a deep link like:

- `http://localhost:5001/issues/PM-10027`

## SMS Strategy

### Phase 1
Simulated SMS:
- print to console
- store message in DB
- show in UI

### Phase 2
Real SMS:
- Twilio integration
- send to a real phone number

## Record Creation Logic

Each enriched response should map to:
- priority
- status
- issue summary
- likely cause
- recommended actions
- downtime recommendation
- escalation flag
- deep link URL
