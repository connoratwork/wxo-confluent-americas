#!/usr/bin/env python3
"""
Simple consumer to check for fraud detection results.
Specifically looks for CARD_VERIFY test messages.
"""

import argparse
import json
import os
import sys
from datetime import datetime
from confluent_kafka import Consumer, KafkaError
from confluent_kafka.schema_registry import SchemaRegistryClient
from confluent_kafka.schema_registry.json_schema import JSONDeserializer
from confluent_kafka.serialization import SerializationContext, MessageField
from dotenv import load_dotenv

load_dotenv()

def require_env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise ValueError(f"Missing required environment variable: {name}")
    return value

def build_schema_registry_client() -> SchemaRegistryClient:
    return SchemaRegistryClient({
        'url': require_env('SCHEMA_REGISTRY_URL'),
        'basic.auth.user.info': f"{require_env('SCHEMA_REGISTRY_API_KEY')}:{require_env('SCHEMA_REGISTRY_API_SECRET')}"
    })

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Check fraud detection results topic for CARD_VERIFY messages."
    )
    parser.add_argument(
        "--topic",
        dest="topic",
        default="bank.fraud.cp.results",
        help="Kafka topic to consume from (default: bank.fraud.cp.results).",
    )
    return parser.parse_args()

def main():
    args = parse_args()
    # Configure Schema Registry deserializer
    schema_registry_client = build_schema_registry_client()
    json_deserializer = JSONDeserializer(None, schema_registry_client=schema_registry_client)
    
    # Configure consumer
    consumer = Consumer({
        'bootstrap.servers': require_env('KAFKA_BOOTSTRAP_SERVERS'),
        'security.protocol': 'SASL_SSL',
        'sasl.mechanism': 'PLAIN',
        'sasl.username': require_env('KAFKA_API_KEY'),
        'sasl.password': require_env('KAFKA_API_SECRET'),
        'group.id': 'fraud-results-checker',
        'auto.offset.reset': 'earliest',  # Read from beginning
        'enable.auto.commit': False,
    })

    topic = args.topic
    consumer.subscribe([topic])
    
    print(f"\n{'='*80}")
    print(f"Checking topic: {topic}")
    print(f"Looking for card hashes: CARD_VERIFY_AAA, CARD_VERIFY_BBB, CARD_VERIFY_CCC")
    print(f"{'='*80}\n")
    
    found_count = 0
    total_count = 0
    timeout = 30  # seconds
    
    try:
        start_time = datetime.now()
        while (datetime.now() - start_time).seconds < timeout:
            msg = consumer.poll(timeout=1.0)
            
            if msg is None:
                continue
                
            if msg.error():
                if msg.error().code() == KafkaError._PARTITION_EOF:
                    print(f"Reached end of partition. Total messages checked: {total_count}")
                    if found_count == 0:
                        print("\n⚠️  No CARD_VERIFY messages found yet.")
                        print("   The streaming query might still be processing...")
                    break
                else:
                    print(f"Error: {msg.error()}")
                    continue
            
            total_count += 1
            
            # Parse message with Schema Registry
            try:
                value = json_deserializer(msg.value(), SerializationContext('bank.fraud.cp.results', MessageField.VALUE))
                card_hash = value.get('cardHash', '')
                
                # Check if this is one of our verification messages
                if card_hash.startswith('CARD_VERIFY'):
                    found_count += 1
                    print(f"\n{'='*80}")
                    print(f"✅ FOUND #{found_count}: {card_hash}")
                    print(f"{'='*80}")
                    print(f"First Transaction : {value.get('first_txn_id')} in {value.get('first_city')}")
                    print(f"Second Transaction: {value.get('second_txn_id')} in {value.get('second_city')}")
                    print(f"Distance          : {value.get('distance_km', 0):.2f} km")
                    print(f"Elapsed Time      : {value.get('elapsed_sec', 0)} seconds")
                    print(f"Speed             : {value.get('speed_kmh', 0):.2f} km/h")
                    print(f"First Event Time  : {value.get('first_event_ts')}")
                    print(f"{'='*80}\n")
                    
                    if found_count == 3:
                        print("🎉 All 3 verification fraud alerts found!")
                        break
                        
            except json.JSONDecodeError:
                print(f"Failed to parse message at offset {msg.offset()}")
                continue
    
    except KeyboardInterrupt:
        print("\nStopped by user")
    
    finally:
        consumer.close()
        
        print(f"\n{'='*80}")
        print(f"Summary:")
        print(f"  Total messages checked: {total_count}")
        print(f"  CARD_VERIFY messages found: {found_count}")
        if found_count == 0:
            print(f"\n  ⚠️  No verification messages found.")
            print(f"     Either:")
            print(f"     1. The streaming query hasn't processed them yet (wait 2-3 min)")
            print(f"     2. The query isn't running")
            print(f"     3. The watermark is blocking them")
        elif found_count < 3:
            print(f"\n  ⚠️  Only found {found_count}/3 expected messages.")
        else:
            print(f"\n  ✅ Success! All verification fraud alerts detected!")
        print(f"{'='*80}\n")

if __name__ == "__main__":
    main()

# Made with Bob
