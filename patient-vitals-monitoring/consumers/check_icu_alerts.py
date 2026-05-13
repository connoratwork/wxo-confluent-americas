#!/usr/bin/env python3
"""
Quick script to check if icu_alerts topic has messages
"""
import os
from confluent_kafka import Consumer, KafkaError
from dotenv import load_dotenv
import json

load_dotenv(dotenv_path='../config/.env')

def check_topic():
    config = {
        "bootstrap.servers": os.getenv("BOOTSTRAP_SERVERS"),
        "security.protocol": "SASL_SSL",
        "sasl.mechanisms": "PLAIN",
        "sasl.username": os.getenv("SASL_USERNAME"),
        "sasl.password": os.getenv("SASL_PASSWORD"),
        "group.id": "test-icu-alerts-checker",
        "auto.offset.reset": "earliest",
        "enable.auto.commit": False,
    }
    
    consumer = Consumer(config)
    topic = "icu_alerts"
    
    print(f"Checking topic: {topic}")
    print("=" * 60)
    
    try:
        # Get topic metadata
        metadata = consumer.list_topics(topic, timeout=10)
        if topic in metadata.topics:
            topic_metadata = metadata.topics[topic]
            print(f"✓ Topic exists: {topic}")
            print(f"  Partitions: {len(topic_metadata.partitions)}")
            
            # Subscribe and try to read
            consumer.subscribe([topic])
            print(f"\n✓ Subscribed to {topic}")
            print("  Polling for messages (10 seconds)...")
            
            message_count = 0
            for _ in range(10):
                msg = consumer.poll(1.0)
                if msg is None:
                    continue
                if msg.error():
                    if msg.error().code() == KafkaError._PARTITION_EOF:
                        continue
                    print(f"  ✗ Error: {msg.error()}")
                    break
                
                message_count += 1
                if message_count <= 3:
                    try:
                        value = json.loads(msg.value().decode('utf-8'))
                        alert_type = value.get('alertType', 'UNKNOWN')
                        patient_id = value.get('patientId', 'UNKNOWN')
                        print(f"  ✓ Message {message_count}: {alert_type} for patient {patient_id}")
                    except:
                        print(f"  ✓ Message {message_count}: offset={msg.offset()}, partition={msg.partition()}")
            
            print(f"\n{'='*60}")
            if message_count > 0:
                print(f"✓ Found {message_count} messages in topic!")
                print(f"  Flink SQL is generating alerts to: {topic}")
                print(f"  But consumer is reading from: icu.vitals.alerts")
                print(f"\n  FIX: Update .env file:")
                print(f"       ALERTS_INPUT_TOPIC=icu_alerts")
            else:
                print(f"✗ No messages found in topic")
        else:
            print(f"✗ Topic does not exist: {topic}")
            
    except Exception as e:
        print(f"✗ Error: {e}")
    finally:
        consumer.close()

if __name__ == "__main__":
    check_topic()

# Made with Bob
