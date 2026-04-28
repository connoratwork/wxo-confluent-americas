# Quick Start Guide - Fraud Detection v2

Complete setup in 8 steps. All files are ready to use.

---

## Step 1: Create Topic
**Confluent Cloud → Topics → Create Topic**
- Name: `bank.cp.trans.v2`
- Partitions: `1`
- Retention: `604800000` ms

## Step 2: Register Schema
**Confluent Cloud → Schema Registry → Add Schema**
- Subject: `bank.cp.trans.v2-value`
- Type: JSON Schema
- File: `confluent-setup/schemas/card-present-transaction-v2.schema.json`

## Step 3: Create Flink Table
**Confluent Cloud → Flink → SQL Workspace**
- Run: `confluent-setup/sql/create_transactions_table_v2.sql`

## Step 4: Update .env
```bash
cd consumer-app
# Edit .env file
KAFKA_TOPIC=bank.cp.trans.v2
```

## Step 5: Send Test Data
```bash
cd consumer-app
python produce_test_with_current_time.py --csv-file ../confluent-setup/data/test_verification_fraud.csv
```

## Step 6: Start Fraud Detection
**Confluent Cloud → Flink → SQL Workspace**
- Run: `confluent-setup/sql/fraud_detection_v2.sql`

## Step 7: Verify Alerts
```bash
cd consumer-app
python consumer.py --topic bank.fraud.cp.results.v1
```

## Step 8: Done! 🎉
You should see 3 fraud alerts for impossible travel patterns.

---

## Key Files
- ✅ Schema: `confluent-setup/schemas/card-present-transaction-v2.schema.json`
- ✅ Table DDL: `confluent-setup/sql/create_transactions_table_v2.sql`
- ✅ Fraud Query: `confluent-setup/sql/fraud_detection_v2.sql`
- ✅ Producer: `consumer-app/produce_test_with_current_time.py`
- ✅ Test Data: `confluent-setup/data/test_verification_fraud.csv`

## What's Different in v2?
- `eventTime` is INTEGER (milliseconds) not STRING
- Schema, Flink table, and producer all aligned
- No compatibility issues
- Clean setup with no old data

## Need Help?
See `confluent-setup/COMPLETE_SETUP_GUIDE.md` for detailed instructions and troubleshooting.