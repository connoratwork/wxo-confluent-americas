# Deprecation Notice

This document lists deprecated files and their replacements in the project.

## ⚠️ Deprecated Files

The following files are from the **V1 implementation** and should **NOT be used** for new work. They are kept for reference only.

### Schemas

#### ❌ `schemas/card-present-transaction.schema.json`
**Status:** DEPRECATED  
**Reason:** Uses STRING type for `eventTime` field, incompatible with Flink BIGINT  
**Replacement:** `schemas/card-present-transaction-v2.schema.json`  
**Migration:** Use v2 schema with INTEGER timestamps (milliseconds since epoch)

**Key Difference:**
```json
// V1 (DEPRECATED)
"eventTime": {
  "type": "string"
}

// V2 (CURRENT)
"eventTime": {
  "type": "integer"
}
```

### SQL Files

#### ❌ `sql/impossible_travel_detection.sql`
**Status:** DEPRECATED  
**Reason:** May reference v1 table structure with STRING timestamps  
**Replacement:** `sql/fraud_detection_v2.sql`  
**Migration:** Use v2 fraud detection query with proper BIGINT handling

#### ❌ `sql/setup_event_time_column.sql`
**Status:** DEPRECATED  
**Reason:** Attempted workaround for v1 timestamp issues  
**Replacement:** Integrated into `sql/create_transactions_table_v2.sql`  
**Migration:** Use v2 table DDL which includes computed column

#### ❌ `sql/setup_watermark.sql`
**Status:** DEPRECATED  
**Reason:** Separate watermark setup for v1  
**Replacement:** Integrated into `sql/create_transactions_table_v2.sql`  
**Migration:** Use v2 table DDL which includes watermark definition

### Python Files

#### ❌ `consumer-app/produce_test_message.py`
**Status:** DEPRECATED  
**Reason:** Sends STRING timestamps, incompatible with v2 schema  
**Replacement:** `consumer-app/produce_test_with_current_time.py`  
**Migration:** Use new producer which sends INTEGER timestamps

**Key Difference:**
```python
# V1 (DEPRECATED)
event_time = datetime.now().isoformat()

# V2 (CURRENT)
event_time = int(datetime.now().timestamp() * 1000)
```

## ✅ Current (V2) Files

Use these files for all new work:

### Schemas
- ✅ `schemas/card-present-transaction-v2.schema.json` - Transaction schema with INTEGER timestamps
- ✅ `schemas/fraud-alert-agent.schema.json` - Fraud alert schema

### SQL
- ✅ `sql/create_transactions_table_v2.sql` - Table DDL with watermark
- ✅ `sql/fraud_detection_v2.sql` - Fraud detection query

### Python
- ✅ `consumer-app/produce_test_with_current_time.py` - Test data producer
- ✅ `consumer-app/consume_fraud_alerts.py` - Fraud alert consumer
- ✅ `consumer-app/consumer.py` - Generic transaction consumer

### Documentation
- ✅ `COMPLETE_SETUP_GUIDE.md` - Full setup instructions
- ✅ `QUICK_START_V2.md` - Quick reference

## 🔄 Migration Guide

### From V1 to V2

If you have existing V1 implementation, follow these steps:

#### 1. Update Schema
```bash
# Register new v2 schema in Schema Registry
# Upload: schemas/card-present-transaction-v2.schema.json
# To subject: bank.cp.trans.v2-value
```

#### 2. Create New Topic
```bash
# Create topic: bank.cp.trans.v2
# Retention: 5 minutes (for testing) or as needed
# Partitions: 6 (or as needed)
```

#### 3. Update Flink Table
```sql
-- Drop old table (if exists)
DROP TABLE IF EXISTS card_present_transactions;

-- Create new table with v2 DDL
-- Run: sql/create_transactions_table_v2.sql
```

#### 4. Update Fraud Detection Query
```sql
-- Stop old query (if running)
-- Start new query
-- Run: sql/fraud_detection_v2.sql
```

#### 5. Update Producer
```bash
# Stop old producer
# Update .env: KAFKA_TOPIC=bank.cp.trans.v2
# Use: produce_test_with_current_time.py
```

#### 6. Update Consumer
```bash
# For fraud alerts, use: consume_fraud_alerts.py
# For transactions, use: consumer.py with --topic bank.cp.trans.v2
```

## 🚫 Why V1 Was Deprecated

### Problem 1: Schema/Flink Type Mismatch
- **V1 Schema:** `eventTime` as STRING
- **Flink Expected:** BIGINT for timestamp operations
- **Result:** Type conversion errors, watermark issues

### Problem 2: Timestamp Parsing
- **V1 Format:** ISO 8601 strings (e.g., "2026-04-25T10:00:00Z")
- **Flink Requirement:** Milliseconds since epoch
- **Result:** Complex parsing, performance overhead

### Problem 3: Watermark Handling
- **V1 Approach:** Separate watermark setup, manual column creation
- **V2 Approach:** Integrated in table DDL, computed columns
- **Result:** Cleaner, more maintainable code

### Problem 4: Schema Evolution
- **V1 Issue:** Couldn't change STRING → INTEGER (breaking change)
- **V2 Solution:** New topic with new schema
- **Result:** Clean slate, no compatibility issues

## 📊 Comparison Table

| Feature | V1 (Deprecated) | V2 (Current) |
|---------|----------------|--------------|
| Timestamp Type | STRING | INTEGER |
| Timestamp Format | ISO 8601 | Milliseconds since epoch |
| Flink Compatibility | ❌ Requires conversion | ✅ Native support |
| Watermark Setup | Manual, separate | Integrated in DDL |
| Schema Evolution | ❌ Breaking changes | ✅ Clean migration |
| Performance | Slower (parsing) | Faster (native) |
| Maintenance | Complex | Simple |

## ⚠️ Important Warnings

### Do NOT Mix Versions
- ❌ Don't use v1 producer with v2 schema
- ❌ Don't use v2 producer with v1 topic
- ❌ Don't reference v1 tables in v2 queries
- ✅ Always use matching versions across the stack

### Topic Naming
- **V1 Topic:** `bank.cp.trans.v1` (deprecated)
- **V2 Topic:** `bank.cp.trans.v2` (current)
- **Fraud Results:** `bank.fraud.cp.results.v1` (current)

### Schema Registry
- V1 and V2 schemas are **incompatible**
- Cannot evolve v1 → v2 (breaking change)
- Must use separate topics for each version

## 🔍 How to Identify Deprecated Files

### File Naming
- Files **without** version suffix are likely v1
- Files **with** `-v2` suffix are current
- Check `PROJECT_STRUCTURE.md` for complete list

### Content Indicators
- **V1 Schema:** `"eventTime": { "type": "string" }`
- **V2 Schema:** `"eventTime": { "type": "integer" }`
- **V1 SQL:** `eventTime STRING`
- **V2 SQL:** `eventTime BIGINT`
- **V1 Python:** `datetime.now().isoformat()`
- **V2 Python:** `int(datetime.now().timestamp() * 1000)`

## 📚 Additional Resources

- **Migration Details:** See `docs/lessons_learned.md`
- **Setup Guide:** See `COMPLETE_SETUP_GUIDE.md`
- **Project Structure:** See `PROJECT_STRUCTURE.md`
- **Troubleshooting:** See `consumer-app/README.md`

## 🤝 Questions?

If you encounter issues with deprecated files:
1. Check this deprecation notice
2. Review `PROJECT_STRUCTURE.md`
3. Follow `COMPLETE_SETUP_GUIDE.md` for v2 setup
4. Consult `docs/lessons_learned.md` for common issues

## 📅 Deprecation Timeline

- **V1 Created:** Initial implementation
- **V1 Issues Discovered:** Timestamp type mismatch
- **V2 Created:** April 2026
- **V1 Deprecated:** April 2026
- **V1 Removal:** Keep for reference (no planned removal)

---

**Last Updated:** April 26, 2026  
**Current Version:** V2  
**Status:** V1 deprecated, V2 active