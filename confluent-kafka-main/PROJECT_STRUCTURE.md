# Project Structure Documentation

This document provides a complete overview of the project structure, file purposes, and version information.

## 📂 Directory Overview

```
confluent-kafka/
├── README.md                          # Main project documentation
├── PROJECT_STRUCTURE.md               # This file
├── consumer-app/                      # Python applications
├── confluent-setup/                   # Confluent Cloud configuration
└── labs/                              # Workshop materials
```

## 🔵 Current (V2) Implementation

These files represent the **current, working implementation** with INTEGER timestamps.

### Schemas (V2)
- ✅ `confluent-setup/schemas/card-present-transaction-v2.schema.json`
  - Transaction schema with `eventTime` as INTEGER (milliseconds)
  - Use with topic: `bank.cp.trans.v2`
  
- ✅ `confluent-setup/schemas/fraud-alert-agent.schema.json`
  - Fraud alert schema for detection results
  - Use with topic: `bank.fraud.cp.results.v1`

### SQL Files (V2)
- ✅ `confluent-setup/sql/create_transactions_table_v2.sql`
  - Flink table DDL with BIGINT eventTime
  - Includes computed column and watermark
  - **Use this for table creation**

- ✅ `confluent-setup/sql/fraud_detection_v2.sql`
  - Impossible travel detection query
  - Self-join with distance/speed calculations
  - **Use this for fraud detection**

### Python Producers (V2)
- ✅ `consumer-app/produce_test_with_current_time.py`
  - Sends transactions with current INTEGER timestamps
  - Reads from `test_verification_fraud.csv`
  - **Primary producer for testing**

- ✅ `consumer-app/produce_test_message_v2.py`
  - Single message producer with v2 schema
  - Alternative testing tool

### Python Consumers (V2)
- ✅ `consumer-app/consume_fraud_alerts.py`
  - Dedicated fraud alert consumer
  - Uses `fraud-alert-agent` schema
  - **Use this for consuming fraud alerts**

- ✅ `consumer-app/consumer.py`
  - Generic transaction consumer
  - Can consume from any topic with transaction schema
  - Useful for debugging

### Documentation (V2)
- ✅ `confluent-setup/COMPLETE_SETUP_GUIDE.md`
  - Comprehensive 298-line setup guide
  - Step-by-step instructions for v2 implementation

- ✅ `confluent-setup/QUICK_START_V2.md`
  - Quick reference guide (8 steps)
  - Fast setup for experienced users

## 🔴 Legacy (V1) Files

These files are from the **original implementation** with STRING timestamps. They are kept for reference but should not be used.

### Schemas (V1 - Legacy)
- ⚠️ `confluent-setup/schemas/card-present-transaction.schema.json`
  - Old schema with `eventTime` as STRING
  - **Do not use** - causes timestamp parsing errors

### SQL Files (V1 - Legacy)
- ⚠️ `confluent-setup/sql/impossible_travel_detection.sql`
  - Original fraud detection query
  - May reference v1 table structure
  - **Use v2 version instead**

- ⚠️ `confluent-setup/sql/setup_event_time_column.sql`
  - Attempted fix for v1 timestamp issues
  - **Not needed in v2**

- ⚠️ `confluent-setup/sql/setup_watermark.sql`
  - Separate watermark setup for v1
  - **Integrated into v2 table DDL**

### Python Producers (V1 - Legacy)
- ⚠️ `consumer-app/produce_test_message.py`
  - Original producer with STRING timestamps
  - **Use produce_test_with_current_time.py instead**

## 🟡 Utility & Test Files

These files serve specific purposes for testing and verification.

### Test & Verification
- 🔧 `consumer-app/check_fraud_results.py`
  - Quick verification of fraud detection results
  - Useful for debugging

- 🔧 `consumer-app/produce_test_fraud_alert.py`
  - Directly produce fraud alert messages
  - Useful for testing consumer without Flink

### SQL Test Files
- 🔧 `confluent-setup/sql/test_simple_insert.sql`
  - Test basic insert operations
  
- 🔧 `confluent-setup/sql/test_insert_fraud_alert.sql`
  - Test fraud alert insertion

- 🔧 `confluent-setup/sql/insert_fraud_alerts.sql`
  - Manual fraud alert insertion

### Test Data
- 📊 `confluent-setup/data/test_verification_fraud.csv`
  - **Primary test data** - impossible travel scenarios
  - Used by `produce_test_with_current_time.py`

- 📊 `confluent-setup/data/test_basic_transactions.csv`
  - Basic transaction samples

- 📊 `confluent-setup/data/test_fraud_scenarios.csv`
  - Various fraud scenarios

- 📊 `confluent-setup/data/test_global_impossible_travel.csv`
  - Global impossible travel test cases

- 📊 `consumer-app/impossible_travel_transactions.csv`
  - Additional impossible travel data

## 🟢 Alternative Schemas

These schemas serve different purposes or experiments.

### Alternative Fraud Alert Schemas
- 🔄 `confluent-setup/schemas/fraud-alert.schema.json`
  - Alternative fraud alert schema
  - Not currently used

- 🔄 `confluent-setup/schemas/fraud-results-simple.schema.json`
  - Simplified fraud results schema
  - Experimental

### Agent Integration
- 🔄 `confluent-setup/schemas/agent-response.schema.json`
  - Schema for agent responses
  - For future WatsonX integration

## 📚 Documentation Files

### Setup & Configuration
- 📖 `README.md` - Main project overview
- 📖 `PROJECT_STRUCTURE.md` - This file
- 📖 `consumer-app/README.md` - Python app documentation
- 📖 `confluent-setup/COMPLETE_SETUP_GUIDE.md` - Detailed setup
- 📖 `confluent-setup/QUICK_START_V2.md` - Quick reference

### Technical Documentation
- 📖 `confluent-setup/docs/how_fraud_detection_works.md`
  - Algorithm explanation
  - Distance calculation details
  - Threshold configuration

- 📖 `confluent-setup/docs/lessons_learned.md`
  - Troubleshooting guide
  - Common issues and solutions
  - Best practices

### Schema Documentation
- 📖 `confluent-setup/schemas/README.md`
  - Schema registry information
  - Schema evolution notes

### SQL Documentation
- 📖 `confluent-setup/sql/README.md`
  - SQL query documentation
  - Flink SQL reference

## 🎓 Workshop Materials

### Part 1: Confluent CEP
- 📚 `labs/part1-confluent-cep/lab1.1-kafka-basics/`
  - Introduction to Kafka concepts
  
- 📚 `labs/part1-confluent-cep/lab1.2-schema-registry/`
  - Schema Registry fundamentals
  
- 📚 `labs/part1-confluent-cep/lab1.3-flink-sql-basics/`
  - Flink SQL introduction
  
- 📚 `labs/part1-confluent-cep/lab1.4-fraud-detection/`
  - Fraud detection implementation
  
- 📚 `labs/part1-confluent-cep/lab1.5-end-to-end-pipeline/`
  - Complete pipeline walkthrough

### Part 2: WatsonX Orchestrate
- 📚 `labs/part2-watsonx-orchestrate/`
  - AI-powered fraud investigation
  - Agent integration

## 🔧 Configuration Files

### Environment Configuration
- ⚙️ `consumer-app/.env.example`
  - Template for environment variables
  - **Updated for v2 topics**

- ⚙️ `consumer-app/.env`
  - Your actual configuration (not in git)
  - Copy from `.env.example`

### Python Configuration
- ⚙️ `consumer-app/requirements.txt`
  - Python dependencies
  - Includes confluent-kafka, python-dotenv

## 📋 File Usage Matrix

| Purpose | Current File | Legacy File |
|---------|-------------|-------------|
| Transaction Schema | `card-present-transaction-v2.schema.json` ✅ | `card-present-transaction.schema.json` ⚠️ |
| Fraud Alert Schema | `fraud-alert-agent.schema.json` ✅ | `fraud-alert.schema.json` 🔄 |
| Table DDL | `create_transactions_table_v2.sql` ✅ | N/A |
| Fraud Detection | `fraud_detection_v2.sql` ✅ | `impossible_travel_detection.sql` ⚠️ |
| Producer | `produce_test_with_current_time.py` ✅ | `produce_test_message.py` ⚠️ |
| Fraud Consumer | `consume_fraud_alerts.py` ✅ | N/A |
| Transaction Consumer | `consumer.py` ✅ | N/A |
| Setup Guide | `COMPLETE_SETUP_GUIDE.md` ✅ | N/A |
| Quick Start | `QUICK_START_V2.md` ✅ | N/A |

## 🎯 Recommended Workflow

### Initial Setup
1. Read `README.md`
2. Follow `confluent-setup/COMPLETE_SETUP_GUIDE.md`
3. Configure `consumer-app/.env`

### Testing
1. Use `produce_test_with_current_time.py` to send data
2. Use `consume_fraud_alerts.py` to see results
3. Use `check_fraud_results.py` for quick verification

### Development
1. Modify schemas in `confluent-setup/schemas/`
2. Update SQL in `confluent-setup/sql/`
3. Test with Python scripts in `consumer-app/`

## ⚠️ Important Notes

### Version Compatibility
- **Always use v2 files** for new work
- v1 files are kept for reference only
- Mixing v1 and v2 will cause errors

### Topic Naming
- **Transactions**: `bank.cp.trans.v2` (not v1!)
- **Fraud Alerts**: `bank.fraud.cp.results.v1`

### Timestamp Format
- **V2 uses INTEGER**: Milliseconds since epoch
- **V1 used STRING**: ISO 8601 format (deprecated)

### Schema Registry
- Register v2 schemas to correct topics
- Don't try to update v1 schemas (breaking change)
- Create new topics for new schemas

## 🔍 Finding Files

### By Purpose
- **Setup**: Look in `confluent-setup/`
- **Code**: Look in `consumer-app/`
- **Docs**: Look in `confluent-setup/docs/`
- **Labs**: Look in `labs/`

### By Type
- **Schemas**: `confluent-setup/schemas/*.schema.json`
- **SQL**: `confluent-setup/sql/*.sql`
- **Python**: `consumer-app/*.py`
- **Data**: `confluent-setup/data/*.csv`

### By Version
- **V2 (Current)**: Files with `-v2` suffix or in v2 guides
- **V1 (Legacy)**: Files without version suffix
- **Utilities**: Files with `test_`, `check_`, or `produce_` prefix

## 📊 File Statistics

- **Total Python files**: 8
- **Total SQL files**: 9
- **Total Schemas**: 6
- **Total Documentation**: 8+
- **Test Data Files**: 5+

## 🚀 Quick Reference

### Start Here
1. `README.md` - Project overview
2. `confluent-setup/QUICK_START_V2.md` - Fast setup
3. `consumer-app/README.md` - Python apps

### Common Tasks
- **Send test data**: `python3 produce_test_with_current_time.py`
- **View fraud alerts**: `python3 consume_fraud_alerts.py`
- **Check results**: `python3 check_fraud_results.py`

### Troubleshooting
- `confluent-setup/docs/lessons_learned.md` - Common issues
- `consumer-app/README.md` - Python troubleshooting
- `confluent-setup/COMPLETE_SETUP_GUIDE.md` - Detailed steps

## 📝 Maintenance Notes

### When Adding New Files
1. Update this document
2. Add to appropriate README
3. Mark version (v2, v3, etc.)
4. Update file usage matrix

### When Deprecating Files
1. Mark as legacy (⚠️)
2. Document replacement
3. Keep for reference
4. Update guides

### When Creating New Versions
1. Use version suffix (e.g., `-v3`)
2. Create new topics
3. Update all documentation
4. Test thoroughly before deprecating old version