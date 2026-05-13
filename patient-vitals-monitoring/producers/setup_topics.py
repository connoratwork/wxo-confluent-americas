#!/usr/bin/env python3
"""
Setup Kafka topics for ICU vitals with proper configuration
"""
import os
from confluent_kafka.admin import AdminClient, NewTopic, ConfigResource, ResourceType
from dotenv import load_dotenv

# Load environment variables
load_dotenv(dotenv_path='../config/.env')

def create_topics():
    """Create Kafka topics with appropriate configuration"""
    
    # Configure admin client
    admin_config = {
        'bootstrap.servers': os.getenv('BOOTSTRAP_SERVERS'),
        'security.protocol': 'SASL_SSL',
        'sasl.mechanisms': 'PLAIN',
        'sasl.username': os.getenv('SASL_USERNAME'),
        'sasl.password': os.getenv('SASL_PASSWORD'),
    }
    
    admin_client = AdminClient(admin_config)
    
    # Define topics with configuration
    topics = [
        NewTopic(
            topic=os.getenv('CRITICAL_VITALS_TOPIC', 'icu.vitals.critical'),
            num_partitions=3,
            replication_factor=3,
            config={
                'retention.ms': '604800000',  # 7 days
                'compression.type': 'gzip',
                'max.message.bytes': '1048576',  # 1MB
            }
        ),
        NewTopic(
            topic=os.getenv('STANDARD_VITALS_TOPIC', 'icu.vitals.standard'),
            num_partitions=3,
            replication_factor=3,
            config={
                'retention.ms': '2592000000',  # 30 days
                'compression.type': 'gzip',
                'max.message.bytes': '1048576',  # 1MB
            }
        ),
        NewTopic(
            topic=os.getenv('ALERTS_TOPIC', 'icu.vitals.alerts'),
            num_partitions=3,
            replication_factor=3,
            config={
                'retention.ms': '2592000000',  # 30 days
                'compression.type': 'gzip',
                'max.message.bytes': '1048576',  # 1MB
            }
        ),
    ]
    
    # Create topics
    fs = admin_client.create_topics(topics, validate_only=False)
    
    # Wait for operation to complete
    for topic, f in fs.items():
        try:
            f.result()  # The result itself is None
            print(f"✓ Topic '{topic}' created successfully")
        except Exception as e:
            if "already exists" in str(e).lower():
                print(f"ℹ Topic '{topic}' already exists")
            else:
                print(f"✗ Failed to create topic '{topic}': {e}")
    
    # List existing topics
    print("\n📋 Existing topics:")
    metadata = admin_client.list_topics(timeout=10)
    for topic in metadata.topics:
        if 'icu' in topic or 'vitals' in topic or 'alerts' in topic:
            print(f"  - {topic}")

if __name__ == "__main__":
    print("🏥 Setting up ICU Vitals Kafka Topics\n")
    create_topics()
    print("\n✅ Topic setup complete!")

# Made with Bob
