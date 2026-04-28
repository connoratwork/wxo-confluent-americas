# Lessons Learned: V1 → V2 Migration

## Critical Issues Resolved in V2

### 1. ❌ V1: STRING Timestamps → ✅ V2: INTEGER Timestamps
**Problem:** V1 used ISO 8601 strings (`"2026-04-21T10:15:00Z"`) which caused Flink parsing errors and required complex normalization.

**Solution:** V2 uses INTEGER milliseconds since epoch (`1745625600000`):
- Native Flink compatibility with `TO_TIMESTAMP_LTZ(eventTime, 3)`
- No parsing errors or format inconsistencies
- Simpler producer code: `int(datetime.now().timestamp() * 1000)`

### 2. ❌ V1: Schema Compatibility Issues
**Problem:** Using `"const": true` for `cardPresent` field caused Flink to fail parsing due to unsupported JSON Schema constructs.

**Solution:** V2 uses simple boolean type without constraints:
```json
"cardPresent": {
  "type": "boolean",
  "description": "Always true for card-present transactions"
}
```

### 3. ❌ V1: CREATE TABLE Confusion → ✅ V2: ALTER TABLE Pattern
**Problem:** Attempting to use `CREATE TABLE` DDL when Confluent Cloud auto-creates tables from topics in the UI.

**Solution:** V2 uses `ALTER TABLE` to modify auto-created tables:
```sql
ALTER TABLE `bank.cp.trans.v2` ADD (
  event_ts AS TO_TIMESTAMP_LTZ(eventTime, 3),
  WATERMARK FOR event_ts AS event_ts - INTERVAL '2' MINUTE
);
```

### 4. ⚠️ Watermark Delay Affects Testing
**Issue:** With a 2-minute watermark delay, fraud matches may not appear immediately during testing.

**Workaround:** 
- Use test data with timestamps > 2 minutes apart
- Wait 2+ minutes after producing transactions before checking results
- Or reduce watermark for testing: `INTERVAL '10' SECOND`

### 5. ⚠️ Duplicate Alerts During Testing
**Issue:** Repeated test runs with same card IDs can produce duplicate fraud alerts.

**Solutions:**
- Use unique card IDs for each test run
- Clear results topic between tests
- Use consumer groups to track processed messages

## V2 Architecture Improvements

### Simplified File Structure
- **V1:** 6 schemas, 7 SQL files, multiple test files
- **V2:** 2 schemas, 3 SQL files, 1 test data file
- **Benefit:** Easier to understand and maintain

### Business-Readable Output
- **V1:** Verbose JSON dumps in console
- **V2:** One-line business format
  - Producer: `[1/10] Card: CARD_ALICE_001 | Location: New York, US | Coords: (40.7128, -74.0060) | Amount: $45.50`
  - Consumer: `🚨 FRAUD DETECTED | Card: CARD_DAVID_004 | Miami, US → Tokyo, JP | Distance: 24427 km in 10 min (146563 km/h)`

### Dedicated Fraud Consumer
- **V1:** Generic `consumer.py` for all topics
- **V2:** Dedicated `consume_fraud_alerts.py` for fraud alerts
- **Benefit:** Specialized formatting and error handling

## Key Takeaways

1. **Use INTEGER for timestamps** - Native Flink support, no parsing issues
2. **ALTER not CREATE** - Confluent Cloud auto-creates tables from topics
3. **Keep schemas simple** - Avoid advanced JSON Schema features that Flink doesn't support
4. **Account for watermarks** - Late-arriving events need time to process
5. **Business-readable output** - Makes debugging and demos much easier
6. **Dedicated consumers** - Better than generic consumers for specific use cases

## Topic Names (V2)

- **Input Topic:** `bank.cp.trans.v2`
- **Output Topic:** `bank.fraud.cp.results.v1`

## Migration Path

If you have V1 running:
1. Create new V2 topics (`bank.cp.trans.v2`, `bank.fraud.cp.results.v1`)
2. Deploy V2 schemas to Schema Registry
3. Run V2 ALTER TABLE statements
4. Deploy V2 fraud detection query
5. Update producers to send INTEGER timestamps
6. Update consumers to read from V2 topics
7. Verify fraud detection works
8. Deprecate V1 topics and queries

See `DEPRECATION_NOTICE.md` for detailed V1 deprecation timeline.