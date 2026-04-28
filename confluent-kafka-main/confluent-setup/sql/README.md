# Flink SQL Queries for Fraud Detection

This directory contains SQL queries for setting up and running fraud detection on Confluent Cloud with Flink SQL.

## Setup Queries (Run Once)

These queries configure your streaming table for fraud detection:

### 1. `setup_event_time_column.sql`
Adds a computed event time column to the transactions table.

**Purpose:** Converts the string `eventTime` field to a proper timestamp type for time-based operations.

**Run once:** After the table is created from the Kafka topic.

```sql
ALTER TABLE `bank.fraud.cp.transactions`
ADD event_ts AS TO_TIMESTAMP_LTZ(...);
```

### 2. `setup_watermark.sql`
Configures watermark for handling late-arriving data.

**Purpose:** Tells Flink to wait up to 2 minutes for out-of-order events.

**Run once:** After adding the event_ts column.

```sql
ALTER TABLE `bank.fraud.cp.transactions`
MODIFY WATERMARK FOR event_ts AS event_ts - INTERVAL '2' MINUTE;
```

## Fraud Detection Query (Run Continuously)

### `impossible_travel_detection.sql`
Main fraud detection query that runs continuously.

**Purpose:** Detects impossible travel patterns by finding transactions on the same card that are:
- Within 2 hours of each other
- More than 300 km apart
- Require travel speed > 800 km/h

**How to run:**
1. Open Confluent Cloud → Flink → SQL workspace
2. Copy the entire query from this file
3. Click "Run"
4. The query will run continuously, processing all new transactions
5. Fraud alerts are written to `bank.fraud.cp.results` topic

**To stop:** Go to Flink → Running statements → Stop the statement

**Monitoring:** View metrics, logs, and status in the Flink UI

## Query Execution Order

1. **First time setup:**
   ```
   1. setup_event_time_column.sql
   2. setup_watermark.sql
   3. impossible_travel_detection.sql (starts continuous processing)
   ```

2. **After restart:**
   ```
   - Only run impossible_travel_detection.sql
   - Setup queries don't need to be re-run
   ```

## Understanding the Fraud Detection Query

### Self-Join Approach
The query uses a self-join on the transactions table to find pairs of transactions:

```sql
FROM `bank.fraud.cp.transactions` a
JOIN `bank.fraud.cp.transactions` b
  ON a.cardHash = b.cardHash              -- Same card
 AND b.event_ts > a.event_ts              -- Second transaction after first
 AND b.event_ts <= a.event_ts + INTERVAL '2' HOUR  -- Within 2 hours
```

### Distance Calculation
Uses simplified Euclidean distance (good enough for fraud detection):

```sql
111 * SQRT(
  POWER(b.merchantLat - a.merchantLat, 2) +
  POWER(b.merchantLon - a.merchantLon, 2)
)
```

- Factor of 111: approximate km per degree of latitude/longitude
- For more precision, use Haversine formula

### Speed Calculation
```sql
distance_km / (elapsed_seconds / 3600.0)
```

Converts seconds to hours and calculates km/h.

### Detection Thresholds
- **Distance:** > 300 km (adjust based on your geography)
- **Speed:** > 800 km/h (faster than commercial aircraft)
- **Time window:** 2 hours (balance between detection and false positives)

## Tuning Parameters

You can adjust these values in `impossible_travel_detection.sql`:

| Parameter | Current Value | Description |
|-----------|---------------|-------------|
| Time window | 2 hours | How far back to look for previous transactions |
| Distance threshold | 300 km | Minimum distance to flag as suspicious |
| Speed threshold | 800 km/h | Minimum speed to flag as impossible |
| Watermark delay | 2 minutes | How long to wait for late events |

## Output Schema

Fraud alerts written to `bank.fraud.cp.results` include:

```
cardHash: string              - Card identifier
first_txn_id: string         - First transaction ID
first_event_ts: timestamp    - First transaction time
first_city: string           - First location city
first_country: string        - First location country
first_lat: float             - First location latitude
first_lon: float             - First location longitude
second_txn_id: string        - Second transaction ID
second_event_ts: timestamp   - Second transaction time
second_city: string          - Second location city
second_country: string       - Second location country
second_lat: float            - Second location latitude
second_lon: float            - Second location longitude
elapsed_sec: integer         - Seconds between transactions
distance_km: float           - Distance in kilometers
speed_kmh: float             - Travel speed in km/h
```

## Troubleshooting

### Query won't start
- Verify event_ts column exists
- Verify watermark is configured
- Check Flink compute pool is running

### No fraud detected
- Load test data: `test_global_impossible_travel.csv`
- Verify thresholds aren't too strict
- Check that transactions have valid lat/lon

### High latency
- Increase Flink compute pool size
- Reduce time window (2 hours → 1 hour)
- Add more selective filters

### Too many false positives
- Increase distance threshold (300 → 500 km)
- Increase speed threshold (800 → 1000 km/h)
- Add additional filters (e.g., minimum transaction amount)

## Additional Resources

- [Flink SQL Documentation](https://docs.confluent.io/cloud/current/flink/index.html)
- [Temporal Joins](https://nightlies.apache.org/flink/flink-docs-master/docs/dev/table/sql/queries/joins/)
- [Lab 1.4: Fraud Detection](../../labs/part1-confluent-cep/lab1.4-fraud-detection/README.md)