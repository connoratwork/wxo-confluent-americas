# Lab 1: Confluent Cloud Setup - Introduction

## 🎯 Welcome to the Fraud Detection Bootcamp!

This lab is your gateway to building a **real-time fraud detection system** using Confluent Cloud's powerful streaming platform. By the end of this bootcamp, you'll have hands-on experience with industry-leading technologies used by major financial institutions worldwide.

---

## 📚 What You'll Learn

### Core Concepts
- **Stream Processing Fundamentals**: Understanding real-time data pipelines
- **Event-Driven Architecture**: Building reactive systems that respond to events as they happen
- **Schema Management**: Ensuring data quality and consistency across your pipeline
- **Complex Event Processing**: Detecting patterns across multiple events in real-time

### Technical Skills
- Setting up and configuring Kafka clusters in the cloud
- Designing and implementing streaming data schemas
- Writing Flink SQL queries for real-time analytics
- Implementing fraud detection algorithms using stream processing
- Managing API keys and security credentials

---

## 🏗️ What You'll Build

### The Fraud Detection System

You will build a complete, production-ready fraud detection pipeline that:

```
┌─────────────────────────────────────────────────────────────────┐
│                      Confluent Cloud Platform                    │
│                                                                  │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │  INPUT: Card Transaction Stream                            │ │
│  │  Topic: bank.cp.trans.v2                                   │ │
│  │  • Real-time card swipes from POS terminals                │ │
│  │  • ATM withdrawals                                         │ │
│  │  • Online purchases                                        │ │
│  └──────────────────────┬─────────────────────────────────────┘ │
│                         │                                        │
│                         ▼                                        │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │  PROCESSING: Flink SQL Fraud Detection Engine              │ │
│  │  • Analyzes transaction patterns in real-time              │ │
│  │  • Detects impossible travel (same card, distant locations)│ │
│  │  • Calculates distance and speed between transactions      │ │
│  │  • Applies business rules (300km, 800km/h thresholds)     │ │
│  └──────────────────────┬─────────────────────────────────────┘ │
│                         │                                        │
│                         ▼                                        │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │  OUTPUT: Fraud Alert Stream                                │ │
│  │  Topic: bank.fraud.cp.results.v1                           │ │
│  │  • High-confidence fraud alerts                            │ │
│  │  • Detailed context for investigation                      │ │
│  │  • Ready for downstream action systems                     │ │
│  └────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
```

---

## 💡 The Business Problem

### Credit Card Fraud: A $32 Billion Problem

Credit card fraud costs the global economy billions annually. One of the most common fraud patterns is **impossible travel** - when a stolen card is used in multiple distant locations within an impossibly short timeframe.

### Real-World Example

**Legitimate Use:**
- 9:00 AM: Coffee shop in San Francisco ($5.50)
- 9:45 AM: Gas station in San Francisco ($45.00)
- ✅ Normal pattern: Same city, reasonable time gap

**Fraudulent Use:**
- 10:00 AM: Restaurant in Miami, FL ($87.50)
- 10:15 AM: Electronics store in Tokyo, Japan ($1,299.00)
- ⚠️ **FRAUD ALERT**: 11,265 km traveled in 15 minutes = 45,060 km/h!

This is physically impossible and indicates the card has been compromised.

---

## 🎓 Learning Objectives

By completing this lab, you will be able to:

### 1. **Environment Setup** (15 minutes)
- ✅ Create and configure Confluent Cloud environments
- ✅ Provision Kafka clusters with appropriate settings
- ✅ Generate and manage API keys securely
- ✅ Understand cloud resource organization

### 2. **Data Architecture** (20 minutes)
- ✅ Design Kafka topics for streaming data
- ✅ Register and validate JSON schemas
- ✅ Implement data contracts for quality assurance
- ✅ Configure topic partitioning and retention

### 3. **Stream Processing** (30 minutes)
- ✅ Set up Flink compute pools
- ✅ Write SQL queries for stream processing
- ✅ Implement event-time processing with watermarks
- ✅ Create self-joins for pattern detection

### 4. **Fraud Detection Logic** (25 minutes)
- ✅ Implement distance calculations (Haversine formula)
- ✅ Calculate transaction velocity (speed)
- ✅ Apply business rules and thresholds
- ✅ Generate structured fraud alerts

---

## 📋 Prerequisites

### Required
- **Confluent Cloud Account**: [Sign up for free trial](https://www.confluent.io/confluent-cloud/tryfree/)
- **Basic SQL Knowledge**: Understanding of SELECT, JOIN, WHERE clauses
- **JSON Familiarity**: Ability to read and understand JSON structures

### Recommended
- Understanding of Kafka concepts (topics, producers, consumers)
- Basic knowledge of streaming vs. batch processing
- Familiarity with cloud platforms (AWS, GCP, or Azure)

### Time Commitment
- **Lab Duration**: 90-120 minutes
- **Difficulty Level**: Intermediate
- **Hands-on Focus**: 80% practical, 20% theory

---

## 🎯 Success Criteria

You will have successfully completed this lab when:

1. ✅ Your Kafka cluster is running and accessible
2. ✅ Both input and output topics are created with schemas
3. ✅ Flink SQL query is running continuously
4. ✅ You can send test transactions and receive fraud alerts
5. ✅ You understand how the fraud detection algorithm works

---

## 🚀 What Happens After This Lab?

### Lab 2: Testing Fraud Scenarios
- Send realistic transaction data
- Trigger various fraud patterns
- Analyze detection accuracy
- Tune thresholds for optimal performance

### Lab 3: WatsonX Orchestrate Integration
- Connect AI agents to fraud alerts
- Automate investigation workflows
- Generate customer notifications
- Create case management tickets

---

## 💼 Real-World Applications

The skills you learn in this lab are directly applicable to:

- **Financial Services**: Credit card fraud, wire transfer monitoring, account takeover detection
- **E-commerce**: Payment fraud, account abuse, promotional fraud
- **Gaming**: Cheating detection, bot identification, account sharing
- **IoT**: Anomaly detection in sensor data, predictive maintenance
- **Cybersecurity**: Intrusion detection, threat intelligence, log analysis

---

## 📖 Key Technologies

### Confluent Cloud
- Fully managed Apache Kafka service
- Enterprise-grade reliability and scalability
- Built-in monitoring and alerting

### Apache Flink
- Industry-leading stream processing engine
- SQL interface for easy development
- Exactly-once processing guarantees

### Schema Registry
- Centralized schema management
- Data validation and evolution
- Compatibility checking

---

## 🎬 Ready to Start?

Now that you understand what you'll build and why it matters, let's get hands-on!

**Next Step**: [Hands-On Guide](./HANDS_ON_GUIDE.md) - Follow the step-by-step instructions with screenshots

---

## 📚 Additional Resources

- [Confluent Cloud Documentation](https://docs.confluent.io/cloud/current/overview.html)
- [Flink SQL Reference](https://docs.confluent.io/cloud/current/flink/reference/overview.html)
- [Schema Registry Guide](https://docs.confluent.io/platform/current/schema-registry/index.html)
- [Fraud Detection Best Practices](../../../confluent-setup/docs/how_fraud_detection_works.md)

---

**Questions or Issues?** Check the troubleshooting section in the [Hands-On Guide](./HANDS_ON_GUIDE.md) or reach out to your instructor.