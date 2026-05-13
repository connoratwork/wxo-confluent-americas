# Flink SQL Execution Guide

This guide covers the execution of Flink SQL table creation for the ICU vitals monitoring system.

## Table of Contents
1. [Critical Vitals Table](#critical-vitals-table)
2. [Standard Vitals Table](#standard-vitals-table)
3. [Troubleshooting](#troubleshooting)

---

## Critical Vitals Table

### Prerequisites
- Confluent Cloud account with Flink enabled
- Schema Registry enabled in your environment
- Topics `icu.vitals.critical` and `icu.vitals.standard` must exist
- Schemas registered in Schema Registry for both topics
- Data producer running (synthetic_vitals_producer.py)

### Steps to Execute in Confluent Cloud

1. **Access Flink SQL Workspace**
   - Log into Confluent Cloud Console
   - Navigate to your environment
   - Select your cluster
   - Click on "Flink" in the left sidebar
   - Click "Open SQL Workspace" or create a new workspace

2. **Execute the CREATE TABLE Statement**
   - Open `01_create_critical_vitals_table.sql`
   - Copy the CREATE TABLE statement (lines 9-63)
   - Paste into the Flink SQL workspace
   - Click "Run" or press Ctrl+Enter

3. **Verify Table Creation**
   ```sql
   DESCRIBE `icu_vitals_critical`;
   ```

4. **Test Data Flow**
   ```sql
   SELECT 
       patientId,
       event_time,
       criticalVitals.heartRate.`value` as heartRate,
       criticalVitals.oxygenSaturation.`value` as o2Sat,
       criticalVitals.bloodPressure.systolic as bpSystolic,
       location.`unit`,
       location.room
   FROM `icu_vitals_critical`
   LIMIT 10;
   ```

### Configuration Details
- **Table Name**: `icu_vitals_critical` (underscores, not dots)
- **Topic**: `icu.vitals.critical` (automatically mapped)
- **Schema Registry Subject**: `icu.vitals.critical-value` (must match topic)
- **Format**: `json-registry` (Schema Registry integration)
- **Watermark**: 10 seconds for late-arriving events
- **Event Time**: Derived from `timestamp` field

---

## Standard Vitals Table

### Prerequisites
Same as Critical Vitals Table above.

### Steps to Execute in Confluent Cloud

1. **Access Flink SQL Workspace**
   - Same as Critical Vitals Table

2. **Execute the CREATE TABLE Statement**
   - Open `02_create_standard_vitals_table.sql`
   - Copy the CREATE TABLE statement (lines 9-63)
   - Paste into the Flink SQL workspace
   - Click "Run" or press Ctrl+Enter

3. **Verify Table Creation**
   ```sql
   DESCRIBE `icu_vitals_standard`;
   ```

4. **Test Data Flow**
   ```sql
   SELECT 
       patientId,
       event_time,
       standardVitals.temperature.`value` as temperature,
       standardVitals.respiratoryRate.`value` as respRate,
       standardVitals.endTidalCO2.`value` as etCO2,
       location.`unit`,
       location.room
   FROM `icu_vitals_standard`
   LIMIT 10;
   ```

### Configuration Details
- **Table Name**: `icu_vitals_standard` (underscores, not dots)
- **Topic**: `icu.vitals.standard` (automatically mapped)
- **Schema Registry Subject**: `icu.vitals.standard-value` (must match topic)
- **Format**: `json-registry` (Schema Registry integration)
- **Watermark**: 30 seconds for late-arriving events (longer than critical)
- **Event Time**: Derived from `timestamp` field

---

## Troubleshooting

### Schema Registry Subject Mismatch Error

**Error**: "Cannot create table because the Schema Registry subject 'X' doesn't match the existing one"

**Solution**:
1. **Table names use underscores** (`icu_vitals_critical`), not dots
2. **Topic names use dots** (`icu.vitals.critical`)
3. **Schema Registry subjects** must match the topic name with `-value` suffix: `icu.vitals.critical-value`

When using `'value.format' = 'json-registry'`, Flink automatically:
- Maps table name to topic by replacing underscores with dots
- Looks for Schema Registry subject matching the topic name

**Verification Steps**:
```sql
-- Check if table name follows convention
SHOW TABLES;

-- Verify in Schema Registry (via Confluent Cloud UI):
-- Subject should be: icu.vitals.critical-value
-- Subject should be: icu.vitals.standard-value
```

### Table Creation Issues

**If table creation fails:**
- Verify the topic exists: Check in Confluent Cloud Console → Topics
- Verify Schema Registry is enabled and schemas are registered
- Check Flink compute pool is running and has sufficient resources
- Ensure you have proper permissions (Flink Developer role or higher)
- Verify table name uses underscores, not dots

**Schema Registry Issues:**
- Ensure schemas are registered with correct subject names
- Subject naming: `<topic-name>-value` (e.g., `icu.vitals.critical-value`)
- Verify schema compatibility settings
- Check that `value.format = 'json-registry'` is correctly specified

### Data Flow Issues

**If no data appears:**
- Verify the producer is running (check terminal output)
- Current producer status: 11100+ critical vitals, 1100+ standard vitals produced
- Check topic partitions and consumer lag in Confluent Cloud Console
- Verify the JSON schema in Schema Registry matches the table definition
- Check watermark settings - events older than watermark may be dropped

**Performance Issues:**
- Monitor Flink job metrics in Confluent Cloud Console
- Check for backpressure indicators
- Verify compute pool sizing is adequate for data volume
- Consider adjusting watermark intervals if seeing late data

### Common Errors

**"Table already exists":**
```sql
DROP TABLE IF EXISTS `icu_vitals_critical`;
DROP TABLE IF EXISTS `icu_vitals_standard`;
```

**"Topic not found":**
- Verify topic names match exactly (case-sensitive)
- Topics use dots: `icu.vitals.critical`, `icu.vitals.standard`
- Check that topics are in the same environment/cluster

**"Schema not found":**
- Register schemas using Schema Registry UI or API
- Verify schema subject naming: `<topic-name>-value`
- Example: For topic `icu.vitals.critical`, subject must be `icu.vitals.critical-value`

---

## Table Naming Convention

**Important**: Flink table names and Kafka topic names follow different conventions:

| Component | Naming Convention | Example |
|-----------|------------------|---------|
| Flink Table | Underscores | `icu_vitals_critical` |
| Kafka Topic | Dots | `icu.vitals.critical` |
| Schema Registry Subject | Dots + suffix | `icu.vitals.critical-value` |

Flink automatically converts underscores in table names to dots when mapping to topics.

---

## Next Steps

After creating both tables, you can:
1. Create the alerts table (`03_create_alerts_table.sql`)
2. Set up critical vitals detection (`04_critical_vitals_detection.sql`)
3. Build real-time dashboards and monitoring
4. Implement alerting logic for clinical staff

---

## Additional Resources

- [Confluent Flink SQL Documentation](https://docs.confluent.io/cloud/current/flink/index.html)
- [Schema Registry Documentation](https://docs.confluent.io/platform/current/schema-registry/index.html)
- [Watermark Strategies](https://docs.confluent.io/cloud/current/flink/concepts/timely-stream-processing.html)
- [Flink Table Naming Conventions](https://docs.confluent.io/cloud/current/flink/reference/statements/create-table.html)

---
Generated: 2026-04-29  
Updated: 2026-04-29 (Fixed Schema Registry subject naming)