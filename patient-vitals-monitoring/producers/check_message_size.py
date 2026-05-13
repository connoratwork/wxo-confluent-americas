#!/usr/bin/env python3
"""
Check the size of generated messages
"""
import json
import sys
sys.path.insert(0, '.')

from synthetic_vitals_producer import ICUVitalsProducer

# Create producer instance
producer = ICUVitalsProducer()

# Generate sample messages
critical_msg = producer.generate_critical_vitals(producer.patients[0])
standard_msg = producer.generate_standard_vitals(producer.patients[0])

# Convert to JSON and check sizes
critical_json = json.dumps(critical_msg)
standard_json = json.dumps(standard_msg)

print(f"Critical vitals message size: {len(critical_json.encode('utf-8'))} bytes")
print(f"Standard vitals message size: {len(standard_json.encode('utf-8'))} bytes")
print(f"\nCritical message sample (first 500 chars):\n{critical_json[:500]}")
print(f"\nStandard message sample (first 500 chars):\n{standard_json[:500]}")

# Check Confluent Cloud default max.message.bytes (typically 1MB = 1048576 bytes)
print(f"\nConfluent Cloud default max.message.bytes: 1048576 bytes (1MB)")
print(f"Critical message is {'WITHIN' if len(critical_json.encode('utf-8')) < 1048576 else 'EXCEEDS'} limit")
print(f"Standard message is {'WITHIN' if len(standard_json.encode('utf-8')) < 1048576 else 'EXCEEDS'} limit")

# Made with Bob
