# Real-Time Event Processing with Confluent Cloud and watsonx Orchestrate

## Overview

This repository contains hands-on bootcamps demonstrating how to build intelligent, real-time event processing systems by combining **Confluent Cloud's stream processing capabilities** with **IBM watsonx Orchestrate's AI-powered decision-making**. Each bootcamp showcases a different industry use case, teaching you to detect patterns in streaming data and enrich alerts with AI-driven analysis.

### Available Use Cases

| Use Case | Industry | Description |
|----------|----------|-------------|
| [**Financial Fraud Detection**](financial-fraud-detection/) | Banking & Finance | Detect impossible travel patterns in card transactions and provide AI-powered fraud risk analysis |
| [**Retail Inventory Optimization**](retail-inventory-optimization/) | Retail & E-commerce | Identify inventory velocity spikes and generate AI-driven restocking recommendations |

---

## What You'll Learn

### Core Technical Skills

Across all bootcamps, you will master:

**Stream Processing & Event-Driven Architecture:**
- Configure Confluent Cloud environments and Kafka clusters
- Design and register JSON schemas for streaming data
- Write Flink SQL queries for real-time pattern detection
- Implement complex event processing with time windows and joins
- Manage Kafka producers and consumers with Python

**AI Integration & Orchestration:**
- Create and configure watsonx Orchestrate agents
- Build domain-specific knowledge bases for AI decision-making
- Integrate AI agents with event-driven systems
- Validate and publish structured AI responses
- Handle authentication and API integration securely

**DevOps & Best Practices:**
- Use modern Python package management with uv
- Manage environment variables and secrets securely
- Implement schema validation for data quality
- Monitor and troubleshoot distributed systems
- Apply industry best practices for production deployments

### Business Skills

**Event-Driven Decision Making:**
- Understand real-time pattern detection across industries
- Apply business rules and thresholds effectively
- Balance automation with human oversight
- Interpret system metrics and outcomes

**AI-Augmented Operations:**
- Leverage AI for contextual analysis and recommendations
- Provide explainable AI-driven decisions
- Integrate domain expertise through knowledge bases
- Scale operational workflows with intelligent automation

---

## Common Architecture

All bootcamps follow a consistent two-part architecture:

```
┌─────────────────────────────────────────────────────────────────────┐
│                    PART 1: Event Processing Layer                   │
│                                                                     │
│  Source Events  →  Flink SQL Detection  →  Alert Events             │
│  (Kafka Topic)     (Pattern Recognition)    (Kafka Topic)           │
└────────────────────────────────┬────────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────────┐
│                   PART 2: AI-Powered Analysis Layer                 │
│                                                                     │
│  Python Consumer  →  watsonx Agent  →  Enriched Response            │
│  (Reads Alerts)      (AI Analysis)      (Published to Kafka)        │
└─────────────────────────────────────────────────────────────────────┘
```

**Part 1: Event Processing**
- Ingest streaming events into Kafka topics
- Apply Flink SQL for real-time pattern detection
- Generate structured alerts based on business rules

**Part 2: AI Integration**
- Consume alerts with Python applications
- Enrich alerts using watsonx Orchestrate agents
- Publish AI-enhanced responses back to Kafka

---

**Ready to get started?** Choose a use case above and dive into the bootcamp!