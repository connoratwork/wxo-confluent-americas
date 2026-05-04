# Complete Fashion Inventory Velocity Detection Setup Guide

This guide provides the complete, tested setup for fashion inventory velocity anomaly detection with watsonx Orchestrate integration.

## Prerequisites

- Confluent Cloud account with Kafka cluster
- Flink compute pool running
- Schema Registry enabled
- watsonx Orchestrate instance (for Part 2)
- Python 3.8+ installed locally

---

## Step 1: Create Kafka Topics

**In Confluent Cloud → Topics → Create Topic:**

### Topic 1: Inventory Events

- **Name:** `fashion.inventory.events.v1`
- **Partitions:** `12`
- **Retention:** `604800000` ms (7 days)
- **Cleanup policy:** `delete`

### Topic 2: Velocity Anomaly Alerts

- **Name:** `fashion.velocity.anomalies.v1`
- **Partitions:** `12`
- **Retention:** `604800000` ms (7 days)
- **Cleanup policy:** `delete`

### Topic 3: Agent Responses 

- **Name:** `fashion.agent.responses.v1`
- **Partitions:** `12`
- **Retention:** `604800000` ms (7 days)
- **Cleanup policy:** `delete`

---

## Step 2: Register Schemas

**In Confluent Cloud → Schema Registry → Add Schema:**

### Schema 1: Inventory Events

- **Subject:** `fashion.inventory.events.v1-value`
- **Schema Type:** JSON Schema
- **Schema File:** Use `fashion-inventory-setup/schemas/fashion-inventory-event.schema.json`

**Key fields:**

- `eventTime`: INTEGER (milliseconds since epoch)
- `eventType`: ENUM (SALE, RETURN, TRANSFER_IN, etc.)
- `quantityBefore`, `quantityAfter`, `quantityChange`: Inventory tracking

### Schema 2: Velocity Anomaly Alerts

- **Subject:** `fashion.velocity.anomalies.v1-value`
- **Schema Type:** JSON Schema
- **Schema File:** Use `fashion-inventory-setup/schemas/velocity-anomaly-alert.schema.json`

**Key fields:**

- `velocityRatio`: Current velocity / baseline velocity
- `hoursToStockout`: Estimated time until stockout
- `severity`: CRITICAL | HIGH | MEDIUM | LOW

### Schema 3: Agent Responses 

- **Subject:** `fashion.agent.responses.v1-value`
- **Schema Type:** JSON Schema
- **Schema File:** Use `fashion-inventory-setup/schemas/agent-response.schema.json`

---

## Step 3: Create Flink Tables

**In Confluent Cloud → Flink → SQL Workspace, run:**

### Create Inventory Events Table

```sql
-- Run the complete DDL from:
-- fashion-inventory-setup/sql/create_inventory_table.sql
```

**Verify table created:**

```sql
SHOW TABLES;
DESCRIBE `fashion.inventory.events.v1`;
```

**Expected output:**

```
+------------------+--------+------+-----+--------+-----------+
| name             | type   | null | key | extras | watermark |
+------------------+--------+------+-----+--------+-----------+
| key              | BYTES  | true |     |        |           |
| eventId          | STRING | false|     |        |           |
| eventType        | STRING | false|     |        |           |
| eventTime        | BIGINT | false|     |        |           |
| storeId          | STRING | false|     |        |           |
| productId        | STRING | false|     |        |           |
| sku              | STRING | false|     |        |           |
| size             | STRING | false|     |        |           |
| color            | STRING | false|     |        |           |
| season           | STRING | false|     |        |           |
| category         | STRING | false|     |        |           |
| brand            | STRING | true |     |        |           |
| style            | STRING | true |     |        |           |
| quantityBefore   | INT    | false|     |        |           |
| quantityAfter    | INT    | false|     |        |           |
| quantityChange   | INT    | false|     |        |           |
| unitPrice        | DOUBLE | false|     |        |           |
| transactionId    | STRING | true |     |        |           |
| customerId       | STRING | true |     |        |           |
| event_ts         | TIMESTAMP(3) WITH LOCAL TIME ZONE | true | | COMPUTED | |
+------------------+--------+------+-----+--------+-----------+
```

---

## Step 4: Set Up Python Environment

### Create Virtual Environment

```bash
cd fashion-inventory-consumer
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

### Install Dependencies

```bash
pip install confluent-kafka[json]==2.8.0
pip install requests==2.32.3
pip install python-dotenv==1.0.1
pip install jsonschema==4.23.0
```

Or use requirements.txt:

```bash
pip install -r requirements.txt
```

---

## Step 5: Configure Environment Variables

**Create `.env` file in `fashion-inventory-consumer/`:**

```env
# Confluent Cloud Kafka Configuration
KAFKA_BOOTSTRAP_SERVERS=pkc-xxxxx.us-east-1.aws.confluent.cloud:9092
KAFKA_API_KEY=your_kafka_api_key
KAFKA_API_SECRET=your_kafka_api_secret

# Kafka Topic Configuration
KAFKA_TOPIC=fashion.inventory.events.v1
KAFKA_GROUP_ID=fashion-inventory-consumer-group
KAFKA_AUTO_OFFSET_RESET=earliest

# Schema Registry Configuration
SCHEMA_REGISTRY_URL=https://psrc-xxxxx.us-east-1.aws.confluent.cloud
SCHEMA_REGISTRY_API_KEY=your_schema_registry_api_key
SCHEMA_REGISTRY_API_SECRET=your_schema_registry_api_secret

# Alert Topic Configuration
ALERT_TOPIC=fashion.velocity.anomalies.v1
ALERT_CONSUMER_GROUP_ID=velocity-alert-consumer-group

# watsonx Orchestrate Configuration (Optional - for Part 2)
WXO_INSTANCE_URL=https://api.us-south.watson-orchestrate.cloud.ibm.com/instances/your-instance-id
WXO_AGENT_ID_OR_NAME=your-agent-id
WXO_AUTH_URL=https://iam.cloud.ibm.com/identity/token
WXO_API_KEY=your_wxo_api_key
WXO_INSTANCE_CLOUD=ibmcloud
WXO_TIMEOUT_SECONDS=60

# Agent Response Topic (Optional)
AGENT_RESPONSE_TOPIC=fashion.agent.responses.v1
```

---

## Step 6: Send Test Data

### Option A: Using the Producer Script

```bash
cd fashion-inventory-consumer
python produce_inventory_events.py --csv-file ../fashion-inventory-setup/data/test_winter_jacket_spike.csv
```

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

### Option B: Manual Event Creation

```bash
python produce_single_event.py \
  --sku "JACKET-001-M-BLACK" \
  --quantity-before 100 \
  --quantity-after 75 \
  --event-type SALE
```

**Verify in Confluent Cloud:**

- Go to Topics → fashion.inventory.events.v1 → Messages
- You should see inventory events with INTEGER eventTime values

---

## Step 7: Start Velocity Anomaly Detection

**In Confluent Cloud → Flink → SQL Workspace, run:**

```sql
-- Run the complete detection query from:
-- fashion-inventory-setup/sql/velocity_anomaly_detection.sql
```

**The query will:**

1. Calculate 7-day rolling baseline velocity per SKU
2. Compare current velocity to baseline
3. Detect when velocity exceeds 3x baseline
4. Calculate hours to stockout
5. Generate alerts with severity levels
6. Write alerts to `fashion.velocity.anomalies.v1`

**Monitor query status:**

- Query should show "Running" status
- Check "Metrics" tab for throughput
- View "Logs" for any errors

---

## Step 8: Consume and Verify Alerts

### Option A: Simple Alert Consumer

```bash
cd fashion-inventory-consumer
python consume_velocity_alerts.py
```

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

### Option B: With watsonx Orchestrate Agent

```bash
python consume_velocity_alerts_with_agent.py
```

**This will:**

1. Consume velocity alerts
2. Call watsonx Orchestrate agent
3. Agent checks weather API
4. Agent applies surge pricing
5. Agent sends automated PO email
6. Publish enriched response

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

## Step 9: Test Scenarios

### Scenario 1: Normal Sales (No Alert)

```csv
evt-001,SALE,2026-04-29T08:00:00Z,STORE-NYC-001,JACKET-001,JACKET-001-M-BLACK,M,Black,Winter 2026,Outerwear,NorthStyle,Winter Parka,100,99,-1,89.99,txn-001,CUST-001
evt-002,SALE,2026-04-29T09:00:00Z,STORE-NYC-001,JACKET-001,JACKET-001-M-BLACK,M,Black,Winter 2026,Outerwear,NorthStyle,Winter Parka,99,98,-1,89.99,txn-002,CUST-002
```

**Expected:** No alert (velocity within normal range)

### Scenario 2: Velocity Spike (Alert)

```csv
evt-001,SALE,2026-04-29T08:00:00Z,STORE-NYC-001,JACKET-001,JACKET-001-M-BLACK,M,Black,Winter 2026,Outerwear,NorthStyle,Winter Parka,100,75,-25,89.99,txn-001,CUST-001
```

**Expected:** CRITICAL alert (25 units in 1 hour vs 2 units baseline = 12.5x)

### Scenario 3: Multiple Products

Test with different SKUs to verify per-product baseline calculation.

---

## Step 10: Monitor and Optimize

### Check Flink Query Performance

**In Confluent Cloud → Flink → Your Query:**

- **Metrics Tab:**

  - Records In/Out per second
  - Backpressure indicators
  - Checkpoint duration
- **Logs Tab:**

  - Error messages
  - Warning indicators

### Optimize Query Performance

**If processing is slow:**

1. Increase Flink compute units (CFUs)
2. Adjust watermark interval
3. Tune baseline calculation window
4. Add indexes on frequently joined columns

**Recommended settings:**

```sql
-- Adjust watermark for late data tolerance
WATERMARK FOR `event_ts` AS `event_ts` - INTERVAL '1' MINUTE

-- Tune baseline window
WHERE event_ts > CURRENT_TIMESTAMP - INTERVAL '3' DAY  -- Shorter window
```

---

## Troubleshooting

### No Alerts Generated

**Possible causes:**

1. Flink query not running
2. Insufficient baseline data (< 10 events)
3. Velocity not exceeding 3x threshold
4. Watermark filtering out events

**Solutions:**

```sql
-- Check if baseline data exists
SELECT 
    storeId,
    productId,
    sku,
    COUNT(*) as event_count,
    AVG(ABS(quantityChange)) as avg_velocity
FROM `fashion.inventory.events.v1`
WHERE eventType = 'SALE'
    AND event_ts > CURRENT_TIMESTAMP - INTERVAL '7' DAY
GROUP BY storeId, productId, sku;

-- Check current velocity
SELECT 
    storeId,
    productId,
    sku,
    ABS(quantityChange) as current_velocity,
    event_ts
FROM `fashion.inventory.events.v1`
WHERE eventType = 'SALE'
ORDER BY event_ts DESC
LIMIT 10;
```

### Schema Validation Errors

**Error:** `Additional properties are not allowed`

**Cause:** Mismatch between producer payload and registered schema

**Solution:**

1. Verify schema is registered correctly
2. Check producer is using correct schema file
3. Ensure all required fields are present
4. Remove any extra fields not in schema

### Timestamp Issues

**Error:** `Cannot parse timestamp` or `Watermark not advancing`

**Cause:** Incorrect timestamp format or old data

**Solution:**

```python
# Producer must send INTEGER timestamps (milliseconds)
event_time = int(datetime.now(timezone.utc).timestamp() * 1000)

# NOT string format
# event_time = datetime.now().isoformat()  # ❌ Wrong
```

### watsonx Agent Errors

**Error:** `401 Unauthorized` or `Token exchange failed`

**Cause:** Invalid API key or authentication URL

**Solution:**

1. Verify `WXO_API_KEY` is correct
2. Check `WXO_AUTH_URL` matches your cloud (ibmcloud vs aws)
3. Ensure API key has proper permissions
4. Test token exchange manually:

```bash
curl -X POST https://iam.cloud.ibm.com/identity/token \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "grant_type=urn:ibm:params:oauth:grant-type:apikey&apikey=YOUR_API_KEY"
```

---

## Architecture Overview

```
┌─────────────┐
│ POS System  │ → Sales events
└──────┬──────┘
       │
       ▼
┌─────────────────────────────────────┐
│ Kafka: fashion.inventory.events.v1  │
└──────┬──────────────────────────────┘
       │
       ▼
┌─────────────────────────────────────┐
│ Flink SQL: Velocity Detection       │
│ • Calculate 7-day baseline          │
│ • Compare current vs baseline       │
│ • Detect 3x threshold breach        │
│ • Calculate stockout risk           │
└──────┬──────────────────────────────┘
       │
       ▼
┌─────────────────────────────────────┐
│ Kafka: fashion.velocity.anomalies.v1│
└──────┬──────────────────────────────┘
       │
       ▼
┌─────────────────────────────────────┐
│ watsonx Orchestrate Agent           │
│ • Check weather API                 │
│ • Apply surge pricing               │
│ • Send automated PO email           │
└──────┬──────────────────────────────┘
       │
       ▼
┌─────────────────────────────────────┐
│ Kafka: fashion.agent.responses.v1   │
└─────────────────────────────────────┘
```

---

## Performance Metrics

### Expected Throughput

- **Events/second:** 1,000+
- **End-to-end latency:** < 5 seconds
- **Alert generation:** < 1 second after threshold breach

### Resource Requirements

- **Flink CFUs:** 10-20 (depending on volume)
- **Kafka partitions:** 12 (for parallelism)
- **Consumer instances:** 1-12 (match partitions)

---

## Next Steps

After successful testing:

1. **Tune Detection Thresholds**

   - Adjust velocity ratio threshold (currently 3x)
   - Modify stockout warning window (currently 24 hours)
   - Customize severity levels
2. **Add More Patterns**

   - Low stock detection
   - Seasonal anomaly detection
   - Cross-store correlation
3. **Production Deployment**

   - Set up monitoring dashboards
   - Configure alerting (PagerDuty, Slack)
   - Implement dead-letter queues
   - Add retry logic
4. **Integrate with Business Systems**

   - ERP for automated purchase orders
   - Pricing system for dynamic pricing
   - CRM for customer notifications
   - Analytics platform for reporting

---

## Key Files Reference

### Schemas

- `fashion-inventory-setup/schemas/fashion-inventory-event.schema.json`
- `fashion-inventory-setup/schemas/velocity-anomaly-alert.schema.json`
- `fashion-inventory-setup/schemas/agent-response.schema.json`

### SQL

- `fashion-inventory-setup/sql/create_inventory_table.sql`
- `fashion-inventory-setup/sql/velocity_anomaly_detection.sql`

### Test Data

- `fashion-inventory-setup/data/test_winter_jacket_spike.csv`

### Python Producers/Consumers

- `fashion-inventory-consumer/produce_inventory_events.py`
- `fashion-inventory-consumer/consume_velocity_alerts.py`
- `fashion-inventory-consumer/consume_velocity_alerts_with_agent.py`

---

## Support Resources

- **Confluent Documentation:** https://docs.confluent.io
- **Flink SQL Reference:** https://nightlies.apache.org/flink/flink-docs-stable/
- **watsonx Orchestrate:** https://www.ibm.com/docs/en/watsonx/orchestrate
- **Project Issues:** Check `fashion-inventory-setup/docs/` for troubleshooting

---

**Document Version:** 1.0
**Last Updated:** 2026-04-29
**Status:** Production Ready
