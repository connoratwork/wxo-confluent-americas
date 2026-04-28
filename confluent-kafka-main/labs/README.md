# Fraud Detection with Confluent Kafka CEP & Watsonx Orchestrate

This hands-on lab series teaches you how to build a real-time fraud detection system using Confluent Cloud's Complex Event Processing (CEP) capabilities and integrate it with IBM Watsonx Orchestrate for automated fraud investigation workflows.

## 🎯 Learning Path Overview

The labs are divided into two parts:

### Part 1: Confluent Kafka CEP for Fraud Detection (3-4 hours)
Learn how to configure and use Confluent Cloud's Flink SQL for real-time fraud detection using Complex Event Processing patterns.

### Part 2: Watsonx Orchestrate Agent Integration (2-3 hours)
Learn how to consume fraud events and route them to Watsonx Orchestrate agents for automated investigation and response.

---

## 📚 Part 1: Confluent Kafka CEP for Fraud Detection

### [Lab 1.1: Confluent Cloud Setup & Kafka Basics](part1-confluent-cep/lab1.1-kafka-basics/README.md)
**Duration:** 30-45 minutes

**What You'll Learn:**
- Set up Confluent Cloud environment and Kafka cluster
- Create topics for fraud detection pipeline
- Configure service accounts and API keys
- Set up ACLs for secure access
- Test basic producer/consumer patterns

**Prerequisites:**
- Confluent Cloud account (free trial available)
- Python 3.8+ installed locally
- Basic understanding of Kafka concepts

---

### [Lab 1.2: Schema Registry & Data Modeling](part1-confluent-cep/lab1.2-schema-registry/README.md)
**Duration:** 30-45 minutes

**What You'll Learn:**
- Design transaction schemas for fraud detection
- Register schemas in Confluent Schema Registry
- Implement schema validation in producers
- Load test data from CSV files
- Understand schema evolution strategies

**Prerequisites:**
- Completed Lab 1.1
- Understanding of JSON schema format

---

### [Lab 1.3: Flink SQL Basics & Stream Processing](part1-confluent-cep/lab1.3-flink-sql-basics/README.md)
**Duration:** 45-60 minutes

**What You'll Learn:**
- Introduction to Flink SQL in Confluent Cloud
- Create and query streaming tables
- Configure event time and watermarks
- Handle late-arriving data
- Run continuous streaming queries

**Prerequisites:**
- Completed Lab 1.2
- Basic SQL knowledge
- Understanding of streaming concepts

---

### [Lab 1.4: Fraud Detection with Self-Join](part1-confluent-cep/lab1.4-fraud-detection/README.md)
**Duration:** 60-90 minutes

**What You'll Learn:**
- Implement impossible travel fraud detection
- Use temporal self-joins for pattern matching
- Calculate geographic distances between transactions
- Set detection thresholds (distance, speed)
- Test with realistic fraud scenarios
- Route fraud alerts to results topic

**Prerequisites:**
- Completed Lab 1.3
- Understanding of geospatial calculations
- Familiarity with temporal queries

---

### [Lab 1.5: End-to-End CEP Pipeline](part1-confluent-cep/lab1.5-end-to-end-pipeline/README.md)
**Duration:** 45-60 minutes

**What You'll Learn:**
- Integrate all CEP components
- Monitor Flink job performance
- Handle errors with dead-letter queues
- Optimize query performance
- Prepare fraud events for downstream processing
- Troubleshoot common issues

**Prerequisites:**
- Completed Lab 1.4
- Understanding of monitoring concepts

---

## 🤖 Part 2: Watsonx Orchestrate Agent Integration

### Lab 2.1: Introduction to Watsonx Orchestrate
**Duration:** 30-45 minutes  
**Status:** 🚧 Coming Soon

**What You'll Learn:**
- Overview of Watsonx Orchestrate platform
- Agent architecture and capabilities
- Integration patterns with Kafka
- Authentication and authorization

---

### Lab 2.2: Consuming Fraud Events
**Duration:** 45-60 minutes  
**Status:** 🚧 Coming Soon

**What You'll Learn:**
- Connect Orchestrate agent to Kafka results topic
- Parse and validate fraud event payloads
- Implement event routing logic
- Handle event processing errors

---

### Lab 2.3: Agent Workflows & Actions
**Duration:** 60-90 minutes  
**Status:** 🚧 Coming Soon

**What You'll Learn:**
- Define fraud investigation workflows
- Implement automated response actions
- Configure escalation rules
- Test workflow execution

---

### Lab 2.4: Complete Integration
**Duration:** 45-60 minutes  
**Status:** 🚧 Coming Soon

**What You'll Learn:**
- End-to-end testing of complete system
- Performance monitoring and optimization
- Production deployment considerations
- Troubleshooting integration issues

---

## 🛠️ Technical Stack

- **Confluent Cloud** - Managed Kafka platform
- **Flink SQL** - Stream processing and CEP
- **Schema Registry** - Schema management
- **Python 3.8+** - Producer/consumer applications
- **IBM Watsonx Orchestrate** - AI agent orchestration (Part 2)

---

## 📋 Getting Started

1. Start with [Lab 1.1](part1-confluent-cep/lab1.1-kafka-basics/README.md)
2. Complete labs in sequence
3. Each lab builds on previous concepts
4. Solutions provided for self-paced learning

---

## 🎓 Learning Outcomes

By completing these labs, you will be able to:

✅ Set up and configure Confluent Cloud for production use  
✅ Design and implement real-time fraud detection patterns  
✅ Use Flink SQL for complex event processing  
✅ Monitor and optimize streaming pipelines  
✅ Integrate Kafka with AI agent platforms (Part 2)  
✅ Build end-to-end fraud detection systems

---

## 📞 Support

- **Documentation:** See individual lab README files
- **Issues:** Check troubleshooting sections in each lab
- **Questions:** Refer to lessons learned in `confluent-setup/docs/`

---

## 📄 License

This lab content is provided for educational purposes.