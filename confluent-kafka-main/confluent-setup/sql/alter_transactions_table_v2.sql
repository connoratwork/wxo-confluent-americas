-- Alter Transactions Table to Add Timestamp and Watermark
-- Run this AFTER the topic and table are auto-created in Confluent Cloud
-- Topic: bank.cp.trans.v2

-- Step 1: Add computed timestamp column
-- Converts BIGINT eventTime (milliseconds) to TIMESTAMP_LTZ
ALTER TABLE `bank.cp.trans.v2` 
ADD `event_ts` AS TO_TIMESTAMP_LTZ(`eventTime`, 3);

-- Step 2: Add watermark for event-time processing
-- Allows events up to 2 minutes late
ALTER TABLE `bank.cp.trans.v2` 
ADD WATERMARK FOR `event_ts` AS `event_ts` - INTERVAL '2' MINUTE;

-- Step 3: Verify the changes
DESCRIBE `bank.cp.trans.v2`;

-- Expected output should show:
-- - event_ts column (computed from eventTime)
-- - WATERMARK definition

-- Made with Bob