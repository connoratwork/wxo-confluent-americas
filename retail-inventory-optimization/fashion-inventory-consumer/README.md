# Fashion Inventory Velocity Detection - Python Applications

This directory contains Python applications for producing inventory events and consuming velocity anomaly alerts from Confluent Cloud Kafka.

## 📁 Files

### Producers
- **`produce_inventory_events.py`** ✅ - Send inventory events with current timestamps from CSV
- **`produce_inventory_events.py`** - Send inventory events with current timestamps from CSV

### Consumers
- **`consume_velocity_alerts.py`** ✅ - Read and log velocity anomaly alerts
- **`consume_velocity_alerts_with_agent.py`** - Read alerts, call watsonx Orchestrate, publish responses

### Configuration
- `.env` - Your environment configuration (not in git)
- `.env.example` - Template for environment variables
- `requirements.txt` - Python dependencies

---

## 🚀 Quick Start

### 1. Create Virtual Environment

```bash
cd fashion-inventory-consumer
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment

```bash
cp .env.example .env
```

Edit `.env` and set your Confluent Cloud credentials:

```env
KAFKA_BOOTSTRAP_SERVERS=pkc-xxxxx.us-east-1.aws.confluent.cloud:9092
KAFKA_API_KEY=your_kafka_api_key
KAFKA_API_SECRET=your_kafka_api_secret
KAFKA_TOPIC=fashion.inventory.events.v1

SCHEMA_REGISTRY_URL=https://psrc-xxxxx.us-east-1.aws.confluent.cloud
SCHEMA_REGISTRY_API_KEY=your_schema_registry_api_key
SCHEMA_REGISTRY_API_SECRET=your_schema_registry_api_secret

ALERT_TOPIC=fashion.velocity.anomalies.v1
```

---

## 📤 Producing Inventory Events

### Send Test Data (Winter Jacket Spike)

```bash
python produce_inventory_events.py --csv-file ../fashion-inventory-setup/data/test_winter_jacket_spike.csv
```

**What it does:**
- Reads 25 inventory events from CSV
- Adjusts timestamps to current time
- Preserves relative timing between events
- Simulates velocity spike (2 units/hr → 25 units/hr)
- Uses INTEGER timestamps (milliseconds since epoch)
- Serializes with Schema Registry JSON format

**Expected output:**
```
========================================
FASHION INVENTORY PRODUCER
========================================
Producing 25 events to topic: fashion.inventory.events.v1

[1/25] Event: evt-001 | SKU: JACKET-001-M-BLACK | Qty: 100→99 | Store: STORE-NYC-001
[2/25] Event: evt-002 | SKU: JACKET-001-M-BLACK | Qty: 99→98 | Store: STORE-NYC-001
...
[25/25] Event: evt-025 | SKU: JACKET-001-M-BLACK | Qty: 8→3 | Store: STORE-NYC-001

========================================
PRODUCER COMPLETE
========================================
Messages sent: 25
```

### Send with Delay Between Messages

```bash
python produce_inventory_events.py \
  --csv-file ../fashion-inventory-setup/data/test_winter_jacket_spike.csv \
  --send-delay 1
```

---

## 📥 Consuming Velocity Alerts

### Simple Alert Consumer

```bash
python consume_velocity_alerts.py
```

**What it does:**
- Consumes from `fashion.velocity.anomalies.v1`
- Deserializes alert payloads
- Logs velocity spike details
- Shows severity, velocity ratio, stockout risk

**Expected output:**
```
========================================
VELOCITY ALERT MONITOR
========================================
Monitoring topic: fashion.velocity.anomalies.v1

🚨 VELOCITY SPIKE DETECTED
========================================
Alert ID       : ALERT-1714380930-JACKET-001-M-BLACK
Product        : JACKET-001-M-BLACK
Store          : STORE-NYC-001
Severity       : CRITICAL
Current Velocity: 25.0 units/hour
Baseline       : 2.0 units/hour
Velocity Ratio : 12.5x
Current Stock  : 75 units
Hours to Stockout: 3 hours
Estimated Value: $6,749.25
Recommendation : IMMEDIATE_ACTION_REQUIRED
========================================
```

### With watsonx Orchestrate Agent

```bash
python consume_velocity_alerts_with_agent.py
```

**What it does:**
1. Consumes velocity alerts
2. Calls watsonx Orchestrate agent synchronously
3. Agent checks weather API for context
4. Agent applies surge pricing (+15%)
5. Agent sends automated PO email to vendor
6. Publishes enriched response to agent response topic

**Expected output:**
```
========================================
1. VELOCITY ALERT RECEIVED
========================================
Alert         : VELOCITY_SPIKE
Product       : JACKET-001-M-BLACK
Velocity      : 12.5x baseline
Stock         : 75 units (3 hours to stockout)

========================================
2. AGENT REVIEWING CASE
========================================
Agent         : fashion-inventory-agent
Status        : Calling watsonx Orchestrate...

========================================
3. AGENT DECISION READY
========================================
Weather       : -5°C, Snow (HIGH_IMPACT)
Pricing       : $89.99 → $103.49 (+15%)
Reorder       : 500 units (RUSH)
Email         : PO sent to vendor@supplier.com
Decision      : REORDER_URGENT
Confidence    : HIGH (0.95)

========================================
4. RESULT PUBLISHED
========================================
Output topic  : fashion.agent.responses.v1
Status        : Published successfully
========================================
```

---

## 📋 CSV Format

### Inventory Event CSV Columns

Required columns:

```csv
eventId,eventType,eventTime,storeId,productId,sku,size,color,season,category,brand,style,quantityBefore,quantityAfter,quantityChange,unitPrice,transactionId,customerId
```

**Key fields:**
- `eventId` - Unique event identifier
- `eventType` - SALE | RETURN | TRANSFER_IN | TRANSFER_OUT | ADJUSTMENT | RECEIVING | DAMAGE
- `eventTime` - ISO 8601 timestamp (will be converted to current time)
- `sku` - Full SKU with size and color (used as Kafka key)
- `quantityBefore` / `quantityAfter` - Inventory levels
- `quantityChange` - Change amount (negative for sales)

**Example:**
```csv
evt-001,SALE,2026-04-29T08:00:00Z,STORE-NYC-001,JACKET-001,JACKET-001-M-BLACK,M,Black,Winter 2026,Outerwear,NorthStyle,Winter Parka,100,99,-1,89.99,txn-001,CUST-001
```

---

## 🔧 How It Works

### Producer Flow

1. **Read CSV**: Load inventory events from CSV file
2. **Adjust Timestamps**: Convert to current time (for testing)
3. **Preserve Timing**: Maintain relative time differences between events
4. **Serialize**: Use Schema Registry JSON serializer
5. **Send**: Produce to Kafka topic with `sku` as key
6. **Confirm**: Wait for acknowledgment

### Consumer Flow

#### Simple Alert Consumer
1. **Subscribe**: Connect to `fashion.velocity.anomalies.v1`
2. **Poll**: Fetch alert messages
3. **Deserialize**: Parse alert payload
4. **Process**: Log alert details
5. **Commit**: Acknowledge successful processing

#### watsonx Agent Consumer
1. **Subscribe**: Connect to alert topic
2. **Poll**: Fetch velocity alerts
3. **Deserialize**: Parse alert using schema
4. **Call Agent**: Send to watsonx Orchestrate synchronously
5. **Weather Check**: Agent queries weather API
6. **Pricing Update**: Agent applies surge pricing
7. **Email PO**: Agent sends purchase order email
8. **Validate Response**: Enforce response schema
9. **Publish**: Send response to agent response topic
10. **Commit**: Acknowledge input message

### Schema Registry Integration

Both producers and consumers use Confluent Schema Registry:

- **Producers**: Serialize messages with schema validation
- **Consumers**: Deserialize messages with schema validation
- **Schemas**: Stored in `../fashion-inventory-setup/schemas/`
  - `fashion-inventory-event.schema.json` - Inventory events
  - `velocity-anomaly-alert.schema.json` - Velocity alerts
  - `agent-response.schema.json` - Agent responses

---

## ⚠️ Important Notes

### Timestamp Format

**Producer must send INTEGER timestamps:**
```python
# ✅ Correct
event_time = int(datetime.now(timezone.utc).timestamp() * 1000)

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

### Consumer Selection

**Use the right consumer for the right topic:**

| Topic | Consumer | Schema |
|-------|----------|--------|
| `fashion.inventory.events.v1` | (for debugging) | `fashion-inventory-event` |
| `fashion.velocity.anomalies.v1` | `consume_velocity_alerts.py` | `velocity-anomaly-alert` |
| `fashion.velocity.anomalies.v1` → `fashion.agent.responses.v1` | `consume_velocity_alerts_with_agent.py` ✅ | input: `velocity-anomaly-alert`, output: `agent-response` |

---

## 🐛 Troubleshooting

### Schema Validation Errors

**Error:** `Additional properties are not allowed`

**Cause:** Using wrong schema or extra fields in payload

**Solution:**
- Verify schema is registered correctly
- Check producer uses correct schema file
- Ensure all required fields are present
- Remove any extra fields not in schema

### No Alerts Generated

**Possible causes:**
1. Flink query not running
2. Insufficient baseline data (< 10 events)
3. Velocity not exceeding 3x threshold
4. Watermark filtering out events

**Solution:**
```bash
# Send fresh test data
python produce_inventory_events.py --csv-file ../fashion-inventory-setup/data/test_winter_jacket_spike.csv

# Check Flink query status in Confluent Cloud UI
# Verify query is running
```

### Timestamp Errors

**Error:** `Cannot parse timestamp` or `Watermark not advancing`

**Cause:** Incorrect timestamp format or old data

**Solution:** Use `produce_inventory_events.py` which sends correct INTEGER format

### watsonx Agent Errors

**Error:** `401 Unauthorized` or `Token exchange failed`

**Cause:** Invalid API key or authentication URL

**Solution:**
1. Verify `WXO_API_KEY` is correct
2. Check `WXO_AUTH_URL` matches your cloud
3. Ensure API key has proper permissions
4. Test token exchange manually

### Connection Errors

**Error:** `Failed to connect to broker`

**Cause:** Incorrect credentials or network issues

**Solution:**
1. Verify `.env` has correct `KAFKA_BOOTSTRAP_SERVERS`
2. Check API keys are valid
3. Ensure network allows outbound connections to Confluent Cloud

---

## 📚 Related Documentation

- **[../fashion-inventory-setup/COMPLETE_SETUP_GUIDE.md](../fashion-inventory-setup/COMPLETE_SETUP_GUIDE.md)** - Full setup guide

---

## 🎯 Common Workflows

### Test End-to-End Velocity Detection

```bash
# 1. Send test inventory events
python produce_inventory_events.py --csv-file ../fashion-inventory-setup/data/test_winter_jacket_spike.csv

# 2. Wait 1-2 minutes for Flink processing

# 3. Consume velocity alerts
python consume_velocity_alerts.py

# Expected: 1 CRITICAL velocity spike alert
```

### Test with watsonx Agent

```bash
# 1. Ensure watsonx credentials are in .env
# 2. Send test data
python produce_inventory_events.py --csv-file ../fashion-inventory-setup/data/test_winter_jacket_spike.csv

# 3. Run agent consumer
python consume_velocity_alerts_with_agent.py

# Expected: Agent checks weather, applies pricing, sends PO email
```

---

## 💡 Tips

- **Use SKU as Kafka key** for proper partitioning
- **Test with current timestamps** to avoid watermark issues
- **Monitor Flink query** in Confluent Cloud UI
- **Check Schema Registry** for schema versions
- **Start simple** with alert consumer before adding agent

---

## 🔗 Resources

- [Confluent Python Client](https://docs.confluent.io/kafka-clients/python/current/overview.html)
- [Schema Registry Serializers](https://docs.confluent.io/platform/current/schema-registry/serdes-develop/index.html)
- [watsonx Orchestrate](https://www.ibm.com/docs/en/watsonx/orchestrate)

---

**Last Updated:** 2026-04-29  
**Status:** Production Ready