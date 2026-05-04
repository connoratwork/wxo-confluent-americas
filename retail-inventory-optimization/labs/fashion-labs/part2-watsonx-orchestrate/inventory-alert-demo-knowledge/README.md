# Inventory Alert Demo Knowledge

This folder contains a compact, demo-friendly knowledge set for a watsonx Orchestrate inventory velocity alert processing agent.

## Why this folder exists

The goal is to give the agent just enough reference knowledge to:

- interpret a velocity spike alert
- compare it with product history and trends
- explain inventory risk in simple language
- recommend the next action (reorder, pricing, transfer)

This is intentionally small and explainable for a demo.

## Required manual uploads for Part 2

In Part 2, students should manually upload the following files to the `Fashion Inventory Alert Processor` agent:

- [`agent-guardrails.pdf`](./agent-guardrails.pdf)
- [`inventory-playbook.pdf`](./inventory-playbook.pdf)
- [`decision-rules.pdf`](./decision-rules.pdf)
- [`product-history-baselines.csv`](./product-history-baselines.csv)

These are the required manual knowledge uploads for the lab walkthrough.

## Files in this folder

- `inventory-playbook.md`  
  Lightweight inventory management concepts and demo scenarios the agent should understand.

- `inventory-playbook.pdf`  
  PDF version of the inventory playbook used as a manual upload in the lab.

- `decision-rules.md`  
  Explainable rules for turning an alert plus history into low, medium, or high urgency.

- `decision-rules.pdf`  
  PDF version of the decision rules used as a manual upload in the lab.

- `agent-guardrails.md`  
  Safety and response boundaries for the demo agent.

- `agent-guardrails.pdf`  
  PDF version of the guardrails used as a manual upload in the lab.

- `product-history-baselines.csv`  
  Product baseline data uploaded manually during the lab.

- `product-history-summary.json`  
  Compact per-SKU baseline summaries derived from [`test_winter_jacket_spike.csv`](../../../fashion-inventory-setup/data/test_winter_jacket_spike.csv).

- `product-history-examples.json`  
  Additional example product history records for reference and prompt design.

## Design principles

This knowledge set is:

- compact rather than exhaustive
- explainable rather than model-heavy
- focused on velocity spike demo scenarios
- suitable for retrieval or direct reference by a watsonx Orchestrate agent

## How product history is represented

The raw inventory events remain in [`test_winter_jacket_spike.csv`](../../../fashion-inventory-setup/data/test_winter_jacket_spike.csv).

The JSON files in this folder are useful reference material for understanding the demo history patterns, but the required manual upload for the lab walkthrough is [`product-history-baselines.csv`](./product-history-baselines.csv).

This keeps the demo clean while still allowing the agent to explain why an alert looks urgent.

## Suggested usage in the demo

Use these files as:

- knowledge documents for the agent
- reference material for prompt design
- support material when explaining how the agent derives urgency from product history

For the guided lab flow, follow the required upload list in [`../README.md`](../README.md).