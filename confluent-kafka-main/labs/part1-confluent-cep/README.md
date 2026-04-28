# Part 1: Confluent Cloud Event Processing Labs

Hands-on labs for building a real-time fraud detection system using Confluent Cloud, Kafka, and Flink SQL.

## 🎯 Overview

These labs guide you through building a **production-ready fraud detection system** that identifies impossible travel patterns in card transactions. You'll learn event streaming, stream processing, and real-time analytics using Confluent Cloud's managed services.

## 📚 Labs

### [Lab 1: Complete Confluent Cloud Setup](lab1-confluent-setup/README.md)
**Duration:** 90-120 minutes | **Difficulty:** Intermediate

Build the complete fraud detection infrastructure in Confluent Cloud:
- ✅ Create Kafka topics for transactions and alerts
- ✅ Register JSON schemas for data validation
- ✅ Set up Flink compute pools
- ✅ Write fraud detection SQL queries
- ✅ Configure event-time processing with watermarks

**What you'll build:**
- Input topic: `bank.cp.trans.v2`
- Output topic: `bank.fraud.cp.results.v1`
- Flink SQL query running 24/7
- Complete fraud detection pipeline

**End result:** A working system that automatically detects impossible travel patterns and generates fraud alerts in real-time.

---

### [Lab 2: Testing Fraud Detection Scenarios](lab2-testing-fraud-scenarios/README.md)
**Duration:** 45-60 minutes | **Difficulty:** Beginner-Intermediate

Test your fraud detection system with realistic scenarios:
- ✅ Send test transactions with Python
- ✅ Trigger fraud alerts with impossible travel
- ✅ Consume and analyze fraud alerts
- ✅ Verify detection accuracy
- ✅ Tune detection thresholds

**What you'll test:**
- Legitimate transactions (no alerts)
- Impossible travel (Miami → Tokyo in 10 min)
- Edge cases (threshold boundaries)
- System performance and accuracy

**End result:** Verified fraud detection with 100% accuracy on test scenarios, understanding of how to tune thresholds for different use cases.

---

### Lab 3: Watsonx Agent Integration (Coming Soon)
**Duration:** TBD | **Difficulty:** Advanced

Integrate fraud alerts with IBM Watsonx Orchestrate for automated response:
- 🔜 Build AI agents for fraud investigation
- 🔜 Automate case creation and assignment
- 🔜 Trigger customer notifications
- 🔜 Implement card blocking workflows

---

## 🎓 Learning Path

```
┌─────────────────────────────────────────────────────────────┐
│  Lab 1: Confluent Cloud Setup (90-120 min)                 │
│  ├─ Create topics and schemas                              │
│  ├─ Set up Flink SQL                                       │
│  ├─ Deploy fraud detection query                           │
│  └─ Verify infrastructure                                  │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│  Lab 2: Testing Fraud Scenarios (45-60 min)               │
│  ├─ Send test transactions                                 │
│  ├─ Trigger fraud alerts                                   │
│  ├─ Verify detection accuracy                              │
│  └─ Tune thresholds                                        │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│  Lab 3: Watsonx Integration (TBD)                          │
│  ├─ Build AI agents                                        │
│  ├─ Automate workflows                                     │
│  ├─ Integrate with systems                                 │
│  └─ Deploy to production                                   │
└─────────────────────────────────────────────────────────────┘
```

## 📋 Prerequisites

### Required
- Confluent Cloud account ([Sign up for free trial](https://www.confluent.io/confluent-cloud/tryfree/))
- Python 3.8 or higher
- Terminal/command line access
- Text editor

### Recommended Knowledge
- Basic Kafka concepts (topics, producers, consumers)
- SQL queries (joins, filters, aggregations)
- JSON data format
- Command line basics

### No Prior Experience Needed With
- Flink SQL (we'll teach you)
- Stream processing (covered in labs)
- Fraud detection algorithms (explained step-by-step)

## 🏗️ What You'll Build

### Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                      Confluent Cloud                            │
│                                                                 │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  Kafka Topic: bank.cp.trans.v2                           │  │
│  │  • Card transaction events                               │  │
│  │  • JSON Schema validation                                │  │
│  │  • Partitioned by cardHash                               │  │
│  └────────────────────┬─────────────────────────────────────┘  │
│                       │                                         │
│                       ▼                                         │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  Flink SQL: Fraud Detection                              │  │
│  │  • Self-join on cardHash                                │  │
│  │  • Calculate distance (Haversine)                        │  │
│  │  • Calculate speed (distance/time)                       │  │
│  │  • Filter: distance > 300km, speed > 800km/h            │  │
│  └────────────────────┬─────────────────────────────────────┘  │
│                       │                                         │
│                       ▼                                         │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  Kafka Topic: bank.fraud.cp.results.v1                   │  │
│  │  • Fraud alerts                                          │  │
│  │  • JSON Schema validation                                │  │
│  │  • Ready for downstream processing                       │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
         ▲                                    │
         │                                    │
    [Producer]                           [Consumer]
    Python App                           Python App
```

### Business Problem

**Credit card fraud costs billions annually.** One common pattern is **impossible travel**:
- Card used in Miami at 10:00 AM
- Same card used in Tokyo at 10:10 AM
- Distance: 24,427 km in 10 minutes = 146,563 km/h ⚠️

This is physically impossible and indicates fraud. Your system will detect these patterns in **real-time** (< 1 second latency).

## 🎯 Learning Objectives

By completing these labs, you will be able to:

### Technical Skills
- ✅ Design and implement event-driven architectures
- ✅ Create and configure Kafka topics
- ✅ Register and manage JSON schemas
- ✅ Write Flink SQL for stream processing
- ✅ Implement temporal joins and windowing
- ✅ Configure event-time processing with watermarks
- ✅ Build producers and consumers in Python
- ✅ Monitor and troubleshoot streaming applications

### Business Skills
- ✅ Understand fraud detection patterns
- ✅ Analyze detection accuracy (precision/recall)
- ✅ Tune thresholds for business requirements
- ✅ Balance false positives vs false negatives
- ✅ Calculate ROI of fraud prevention

### System Design
- ✅ Real-time vs batch processing trade-offs
- ✅ Schema evolution and compatibility
- ✅ Scalability and performance optimization
- ✅ Monitoring and observability
- ✅ Production deployment best practices

## 📊 Expected Outcomes

### After Lab 1
- ✅ Working fraud detection system in Confluent Cloud
- ✅ Topics, schemas, and Flink SQL configured
- ✅ Understanding of event-time processing
- ✅ Knowledge of stream-stream joins

### After Lab 2
- ✅ Verified fraud detection accuracy (100% on test data)
- ✅ Experience with producers and consumers
- ✅ Understanding of threshold tuning
- ✅ Confidence in system reliability

### After Lab 3 (Coming Soon)
- 🔜 Integrated AI-powered fraud response
- 🔜 Automated investigation workflows
- 🔜 Production-ready deployment
- 🔜 End-to-end fraud prevention system

## 🚀 Getting Started

1. **Start with Lab 1** to build the infrastructure
2. **Complete Lab 2** to test and verify
3. **Wait for Lab 3** for AI integration

Each lab is self-contained with:
- Clear learning objectives
- Step-by-step instructions
- Checkpoints to verify progress
- Troubleshooting guides
- Best practices

## 💡 Tips for Success

1. **Follow labs in order** - Each builds on the previous
2. **Complete all checkpoints** - Verify each step before moving on
3. **Save your credentials** - You'll need them throughout
4. **Take your time** - Understanding is more important than speed
5. **Experiment** - Try variations and edge cases
6. **Ask questions** - Use troubleshooting guides and documentation

## 🔗 Additional Resources

### Documentation
- [Project README](../../README.md) - Solution overview
- [Complete Setup Guide](../../confluent-setup/COMPLETE_SETUP_GUIDE.md) - Quick reference
- [How Fraud Detection Works](../../confluent-setup/docs/how_fraud_detection_works.md) - Technical deep dive
- [Lessons Learned](../../confluent-setup/docs/lessons_learned.md) - Troubleshooting tips

### Confluent Resources
- [Confluent Cloud Documentation](https://docs.confluent.io/cloud/current/overview.html)
- [Flink SQL Reference](https://docs.confluent.io/cloud/current/flink/reference/overview.html)
- [Schema Registry Guide](https://docs.confluent.io/platform/current/schema-registry/index.html)
- [Python Client Docs](https://docs.confluent.io/kafka-clients/python/current/overview.html)

### Community
- [Confluent Community Forum](https://forum.confluent.io/)
- [Confluent Slack](https://confluentcommunity.slack.com/)
- [Stack Overflow](https://stackoverflow.com/questions/tagged/confluent)

## 🎓 Certification Path

These labs prepare you for:
- Confluent Certified Developer for Apache Kafka (CCDAK)
- Confluent Certified Administrator for Apache Kafka (CCAAK)
- Confluent Certified Developer for Apache Flink

## 📝 Feedback

We'd love to hear about your experience:
- What worked well?
- What was confusing?
- What would you like to see added?

Please open an issue or submit a PR with suggestions!

---

**Ready to start?** → [Begin Lab 1: Complete Confluent Cloud Setup](lab1-confluent-setup/README.md)