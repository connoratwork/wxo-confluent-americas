# Python Kafka Producers and Consumers

This directory contains Python applications for producing transaction events and consuming fraud alerts from Confluent Cloud Kafka.

## 📁 Files

### Consumers
- **`consume_fraud_alerts.py`** ✅ - Read and log raw fraud alerts from the results topic
- **`consume_fraud_alerts_with_agent.py`** ✅ - Read fraud alerts, call watsonx Orchestrate synchronously, validate the agent response, and publish to the agent response topic
- `consumer.py` - Generic transaction consumer
- `check_fraud_results.py` - Verify fraud detection results

### Producers
- **`produce_test_with_current_time.py`** ✅ - Send test transactions with current timestamps
- `produce_test_message.py` - Send single test message (legacy)
- `produce_test_message_v2.py` - Send test message with v2 schema
- `produce_test_fraud_alert.py` - Send test fraud alert directly

### Configuration
- `.env` - Your environment configuration (not in git)
- `.env.example` - Template for environment variables
- `requirements.txt` - Python dependencies

### Data
- `impossible_travel_transactions.csv` - Test data for impossible travel scenarios

## 🚀 Quick Start

### 1. Create Virtual Environment

```bash
cd consumer-app
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment

```bash
cp .env.example .env
```

Edit `.env` and set your Confluent Cloud credentials.

**Required variables for Kafka and Schema Registry:**
```bash
KAFKA_BOOTSTRAP_SERVERS=pkc-xxxxx.us-central1.gcp.confluent.cloud:9092
KAFKA_API_KEY=your_kafka_api_key
KAFKA_API_SECRET=your_kafka_api_secret
KAFKA_TOPIC=bank.cp.trans.v2
KAFKA_GROUP_ID=ds.bank-fraud-cp-consumer-group
KAFKA_AUTO_OFFSET_RESET=earliest

SCHEMA_REGISTRY_URL=https://psrc-xxxxx.us-central1.gcp.confluent.cloud
SCHEMA_REGISTRY_API_KEY=your_schema_registry_api_key
SCHEMA_REGISTRY_API_SECRET=your_schema_registry_api_secret
```

**Required variables for the synchronous watsonx Orchestrate path:**
```bash
WXO_INSTANCE_URL=https://your-wxo-instance.example.com
WXO_AGENT_ID_OR_NAME=fraud-alert-agent
WXO_AUTH_URL=https://iam.platform.saas.ibm.com/siusermgr/api/1.0/apikeys/token
WXO_API_KEY=your_wxo_api_key
```

`WXO_API_KEY` is not sent directly as the bearer token. The client first exchanges it with IBM IAM by `POST`ing JSON to `WXO_AUTH_URL`:

```json
{
  "apikey": "your_wxo_api_key"
}
```

The token exchange response may return the bearer value in either `token` or `access_token`. The Python client normalizes both and caches the token in-process until shortly before expiry.

**Optional variables:**
```bash
WXO_TIMEOUT_SECONDS=60
RESULT_MODE=stdout
RESULT_TOPIC=bank.fraud.cp.results.v1
AGENT_RESPONSE_TOPIC=agent.fraud.response.v1
AGENT_CONSUMER_GROUP_ID=fraud-alert-agent-consumer-group
DLQ_TOPIC=bank.fraud.cp.dlq
```

## 📤 Producing Test Data

### Send Impossible Travel Test Transactions

**Recommended method:**
```bash
python3 produce_test_with_current_time.py
```

This sends 6 transactions with **current timestamps**, including 3 impossible travel scenarios:
- **Paris → Tokyo**: 5 minutes, 15,310 km (183,723 km/h)
- **Miami → Sydney**: 4 minutes, 26,525 km (397,868 km/h)
- **Berlin → Los Angeles**: 6 minutes, 14,756 km (147,561 km/h)

**Features:**
- Reads from `../confluent-setup/data/test_verification_fraud.csv`
- Adjusts timestamps to current time
- Uses v2 schema with INTEGER timestamps (milliseconds since epoch)
- Serializes with Schema Registry JSON format
- Shows clear output for each message sent

**Output:**
```
========================================
SENDING MESSAGE 1/6
========================================
Topic: bank.cp.trans.v2
Key  : CARD_VERIFY_AAA_xxxxx
----------------------------------------
Payload Preview:
{
  "transactionId": "txn-verify-001",
  "cardHash": "CARD_VERIFY_AAA_xxxxx",
  "eventTime": 1745632800000,
  "merchantCity": "Paris",
  "merchantCountry": "FR",
  ...
}
✅ Message sent successfully
```

### Send Custom CSV Data

```bash
python3 produce_test_message.py --csv-file path/to/your/data.csv
```

Optional delay between messages:
```bash
python3 produce_test_message.py --csv-file data.csv --send-delay 1
```

## 📥 Consuming Messages

### Consume Fraud Alerts Only

Use this to inspect the raw fraud results topic without invoking the agent:
```bash
python3 consume_fraud_alerts.py
```

**Features:**
- Consumes from `bank.fraud.cp.results.v1`
- Deserializes the inbound fraud alert payload
- Logs the detected travel pattern and speed metrics
- Leaves the original working consumer path unchanged

### Consume Fraud Alerts and Call watsonx Orchestrate

Use this for the synchronous end-to-end demo flow:
```bash
python3 consume_fraud_alerts_with_agent.py
```

**What it does:**
1. Consumes a raw fraud alert from `bank.fraud.cp.results.v1`
2. Builds a normalized JSON payload for the watsonx Orchestrate agent
3. Calls the agent synchronously over HTTP
4. Validates the returned payload against `fraud-alert-agent.schema.json`
5. Publishes the validated response to `agent.fraud.response.v1`
6. Commits the Kafka offset only after publish succeeds

**Features:**
- Keeps the original consumer intact
- Uses a separate inbound schema and agent response schema
- Enforces schema validation before publishing
- Uses `cardHash` as the Kafka key for the response topic
- Supports generic WXO environment placeholders rather than hard-coded instance details
- Exchanges the WXO API key for a bearer token through IBM IAM before calling the agent
- Reuses the exchanged bearer token in-process until it is close to expiry

### Consume Transaction Events

**For debugging transaction messages:**
```bash
python3 consumer.py
```

Or specify a different topic:
```bash
python3 consumer.py --topic bank.cp.trans.v2
```

**Features:**
- Generic consumer for any topic
- Uses transaction schema for deserialization
- Shows topic, partition, offset, key, timestamp
- Pretty-prints JSON payload
- Logs malformed messages clearly

### Check Fraud Detection Results

**Quick verification:**
```bash
python3 check_fraud_results.py
```

Shows summary of fraud alerts without continuous consumption.

## 📋 CSV Format

### Transaction CSV Columns

Required columns for transaction data:

```csv
transactionId,cardHash,accountId,eventTime,amount,currency,merchantId,merchantName,merchantCity,merchantState,merchantCountry,merchantLat,merchantLon,terminalId,posEntryMode,cardPresent,authResult,mcc,channel
```

**Key fields:**
- `transactionId` - Unique transaction identifier
- `cardHash` - Tokenized card identifier (used as Kafka key)
- `eventTime` - Transaction timestamp (ISO 8601 or epoch milliseconds)
- `merchantLat` / `merchantLon` - Location coordinates for fraud detection
- `merchantCity` / `merchantCountry` - Location labels

**Example:**
```csv
txn-001,CARD_AAA_123,ACC_001,2026-04-25T10:00:00Z,100.00,USD,MERCH_001,Coffee Shop,Paris,IDF,FR,48.8566,2.3522,TERM_001,CHIP,true,APPROVED,5812,POS
```

### Fraud Alert CSV Columns

Fraud alerts have a different schema:

```csv
cardHash,alertMessage,firstLocation,secondLocation,distanceKm,timeMinutes,speedKmh,firstTransactionId,secondTransactionId,detectedAt
```

## 🔧 How It Works

### Producer Flow

1. **Read CSV**: Load transaction data from CSV file
2. **Adjust Timestamps**: Convert to current time (for testing)
3. **Serialize**: Use Schema Registry JSON serializer
4. **Send**: Produce to Kafka topic with `cardHash` as key
5. **Confirm**: Wait for acknowledgment

### Consumer Flow

#### Raw fraud alert consumer
1. **Subscribe**: Connect to `bank.fraud.cp.results.v1`
2. **Poll**: Fetch fraud alert messages
3. **Deserialize**: Parse the inbound fraud payload
4. **Process**: Log the alert details
5. **Commit**: Acknowledge successful processing

#### Synchronous watsonx Orchestrate consumer
1. **Subscribe**: Connect to `bank.fraud.cp.results.v1`
2. **Poll**: Fetch fraud alert messages
3. **Deserialize**: Parse the inbound alert using `fraud-alert-input.schema.json`
4. **Build Request**: Normalize transaction and travel fields for the agent
5. **Exchange Token**: Send the IBM IAM request to exchange `WXO_API_KEY` for a bearer token
6. **Call Agent**: Send the request synchronously to watsonx Orchestrate with the exchanged bearer token
7. **Validate Response**: Enforce `fraud-alert-agent.schema.json`
8. **Publish**: Send the final response to `agent.fraud.response.v1`
9. **Commit**: Acknowledge the input message only after successful publish

### Schema Registry Integration

Both producers and consumers use Confluent Schema Registry:

- **Producers**: Serialize messages with schema validation
- **Consumers**: Deserialize messages with schema validation
- **Schemas**: Stored in `../confluent-setup/schemas/`
  - `card-present-transaction-v2.schema.json` - Transaction events
  - `fraud-alert-input.schema.json` - Raw fraud alert input for agent processing
  - `fraud-alert-agent.schema.json` - Enriched fraud agent response payload

## ⚠️ Important Notes

### V2 vs V1 Schemas

**Always use v2:**
- ✅ `bank.cp.trans.v2` - Topic with INTEGER timestamps
- ✅ `card-present-transaction-v2.schema.json` - Correct schema
- ❌ `bank.cp.trans.v1` - Old topic (deprecated)

**Key difference:**
- **v1**: `eventTime` as STRING (ISO 8601)
- **v2**: `eventTime` as INTEGER (milliseconds since epoch)

### Consumer Selection

**Use the right consumer for the right topic:**

| Topic | Consumer | Schema |
|-------|----------|--------|
| `bank.cp.trans.v2` | `consumer.py` | `card-present-transaction-v2` |
| `bank.fraud.cp.results.v1` | `consume_fraud_alerts.py` | `fraud-alert-input` |
| `bank.fraud.cp.results.v1` -> `agent.fraud.response.v1` | `consume_fraud_alerts_with_agent.py` ✅ | input: `fraud-alert-input`, output: `fraud-alert-agent` |

**Common mistakes:**
- Using `consumer.py` for fraud alerts will cause schema validation errors
- Using the response schema as the inbound fraud alert schema will break deserialization

### Timestamp Formats

**Producer must send INTEGER timestamps:**
```python
# ✅ Correct
event_time = int(datetime.now().timestamp() * 1000)

# ❌ Wrong
event_time = datetime.now().isoformat()
```

**Flink expects BIGINT:**
```sql
-- ✅ Correct
eventTime BIGINT

-- ❌ Wrong
eventTime STRING
```

## 🐛 Troubleshooting

### Schema Validation Errors

**Error:** `Additional properties are not allowed`

**Cause:** Using the wrong schema for the topic or validating agent output that does not match the response contract

**Solution:**
- Use `consume_fraud_alerts.py` or `consume_fraud_alerts_with_agent.py` for `bank.fraud.cp.results.v1`
- Use `fraud-alert-input.schema.json` for inbound fraud alerts
- Ensure the agent returns the exact response shape required by `fraud-alert-agent.schema.json`

### No Fraud Alerts

**Possible causes:**
1. Flink query not running in Confluent Cloud
2. No test data sent recently
3. Test data doesn't meet fraud criteria (distance < 300km or speed < 800km/h)

**Solution:**
```bash
# Send fresh test data
python3 produce_test_with_current_time.py

# Check Flink query status in Confluent Cloud UI
# Verify query is running: confluent-setup/sql/fraud_detection_v2.sql
```

### Timestamp Errors

**Error:** `Cannot parse timestamp`

**Cause:** Sending STRING timestamps to INTEGER field

**Solution:** Use `produce_test_with_current_time.py` which sends correct INTEGER format

### watsonx Orchestrate Authentication Errors
+
+**Error:** token exchange fails before the agent call
+
+**Cause:** Missing or invalid `WXO_AUTH_URL` / `WXO_API_KEY`, or the IBM IAM endpoint rejected the request
+
+**Solution:**
+1. Verify `WXO_AUTH_URL=https://iam.platform.saas.ibm.com/siusermgr/api/1.0/apikeys/token`
+2. Verify `WXO_API_KEY` is valid for your watsonx Orchestrate environment
+3. Confirm outbound HTTPS access to the IBM IAM endpoint
+4. Check the consumer logs for the returned HTTP status and response body
+
+### Connection Errors

**Error:** `Failed to connect to broker`

**Cause:** Incorrect credentials or network issues

**Solution:**
1. Verify `.env` has correct `KAFKA_BOOTSTRAP_SERVERS`
2. Check API keys are valid
3. Ensure network allows outbound connections to Confluent Cloud

## 📚 Related Documentation

- **[../README.md](../README.md)** - Project overview
- **[../confluent-setup/COMPLETE_SETUP_GUIDE.md](../confluent-setup/COMPLETE_SETUP_GUIDE.md)** - Full setup guide
- **[../confluent-setup/QUICK_START_V2.md](../confluent-setup/QUICK_START_V2.md)** - Quick reference
- **[../confluent-setup/docs/how_fraud_detection_works.md](../confluent-setup/docs/how_fraud_detection_works.md)** - Algorithm details
- **[../confluent-setup/docs/lessons_learned.md](../confluent-setup/docs/lessons_learned.md)** - Troubleshooting tips

## 🎯 Common Workflows

### Test End-to-End Fraud Detection

```bash
# 1. Send test transactions
python3 produce_test_with_current_time.py

# 2. Wait a few seconds for Flink processing

# 3. Consume fraud alerts
python3 consume_fraud_alerts.py

# Expected: 3 fraud alerts detected
```

### Debug Transaction Flow

```bash
# Send a single transaction
python3 produce_test_message.py

# Consume and verify
python3 consumer.py --topic bank.cp.trans.v2
```

### Verify Fraud Detection

```bash
# Quick check without continuous consumption
python3 check_fraud_results.py
```

## 💡 Tips

- **Use cardHash as Kafka key** for transaction ordering by card
- **Commit offsets manually** for better control
- **Test with current timestamps** to avoid watermark issues
- **Monitor Flink query** in Confluent Cloud UI
- **Check Schema Registry** for schema versions and compatibility

## 🔗 Resources

- [Confluent Python Client](https://docs.confluent.io/kafka-clients/python/current/overview.html)
- [Schema Registry Serializers](https://docs.confluent.io/platform/current/schema-registry/serdes-develop/index.html)
- [Kafka Consumer Configuration](https://docs.confluent.io/platform/current/installation/configuration/consumer-configs.html)