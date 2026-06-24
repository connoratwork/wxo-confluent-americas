# Semiconductor Predictive Maintenance Demo

This folder contains the repurposed implementation assets needed to complete:

- Lab 2: Testing Predictive Maintenance Scenarios
- Part 2: watsonx Orchestrate Agent Integration

## Structure

- `consumer-app/` - Producer, consumers, agent integration, env template, requirements
- `setup/`
  - `data/` - Synthetic telemetry CSV
  - `schemas/` - JSON schemas for all three topics
  - `sql/` - Flink SQL query
- `knowledge/` - Placeholder knowledge-base source files for the agent

## Topics

- Input: `fab.equipment.sensor.events`
- Alerts: `fab.maintenance.anomalies`
- Agent responses: `fab.maintenance.agent.responses`

## Notes

- `eventTime` remains an integer for Flink compatibility.
- The maintenance alert schema uses `timestamp`, not `detectedAt`.
- The knowledge files in `knowledge/` are starter placeholders you can upload to watsonx Orchestrate for the demo.