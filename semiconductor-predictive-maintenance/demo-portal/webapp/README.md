# Demo Portal Web App Skeleton

This web app will provide a Maximo-like CMMS-style experience for the predictive maintenance demo.

## Purpose

The UI should show that when an anomaly is detected:

1. a proactive issue record is created automatically
2. the technician can open the record from a deep link
3. the technician can review diagnostics and recommendations
4. the technician can eventually ask follow-up questions in a chat panel

## Planned Pages

### Dashboard
- list of issue records
- status
- priority
- tool
- anomaly type
- urgency
- created time

### Issue Detail
- record summary
- asset / chamber / subsystem
- likely cause
- recommended actions
- downtime recommendation
- escalation flag
- technician summary
- explanation
- future chat panel

## UI Style Direction

The UI should be:
- CMMS-inspired
- Maximo-like in layout and workflow
- not presented as actual Maximo unless integrated with Maximo

Recommended visual patterns:
- dark header
- left navigation
- summary cards
- detail sections
- status and priority badges
- tabbed or sectioned record layout

## First Milestone

The first milestone is:
- render seeded issue records from SQLite
- show dashboard page
- show issue detail page
- make deep links work
