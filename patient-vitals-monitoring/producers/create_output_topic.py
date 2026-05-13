#!/usr/bin/env python3
"""
Create the ALERTS_OUTPUT_TOPIC (icu.vitals.alerts.enriched) on Confluent Cloud
"""
import os
from confluent_kafka.admin import AdminClient, NewTopic
from dotenv import load_dotenv

# Load environment variables
load_dotenv(dotenv_path='../config/.env')

def create_output_topic():
    """Create the alerts output topic for enriched alerts"""
    
    # Configure admin client
    admin_config = {
        'bootstrap.servers': os.getenv('BOOTSTRAP_SERVERS'),
        'security.protocol': 'SASL_SSL',
        'sasl.mechanisms': 'PLAIN',
        'sasl.username': os.getenv('SASL_USERNAME'),
        'sasl.password': os.getenv('SASL_PASSWORD'),
    }
    
    admin_client = AdminClient(admin_config)
    
    # Get topic name from environment
    output_topic = os.getenv('ALERTS_OUTPUT_TOPIC', 'icu.vitals.alerts.enriched')
    
    # Define the output topic with configuration
    topic = NewTopic(
        topic=output_topic,
        num_partitions=3,
        replication_factor=3,
        config={
            'retention.ms': '2592000000',  # 30 days
            'compression.type': 'gzip',
            'max.message.bytes': '1048576',  # 1MB
            'cleanup.policy': 'delete',
        }
    )
    
    print(f"🏥 Creating output topic: {output_topic}\n")
    
    # Create topic
    fs = admin_client.create_topics([topic], validate_only=False)
    
    # Wait for operation to complete
    for topic_name, f in fs.items():
        try:
            f.result()  # The result itself is None
            print(f"✓ Topic '{topic_name}' created successfully")
        except Exception as e:
            if "already exists" in str(e).lower():
                print(f"ℹ Topic '{topic_name}' already exists")
            else:
                print(f"✗ Failed to create topic '{topic_name}': {e}")
                raise
    
    # List existing topics to confirm
    print("\n📋 Existing ICU/Vitals/Alerts topics:")
    metadata = admin_client.list_topics(timeout=10)
    for topic in sorted(metadata.topics):
        if any(keyword in topic.lower() for keyword in ['icu', 'vitals', 'alerts']):
            print(f"  - {topic}")

if __name__ == "__main__":
    print("=" * 60)
    print("Creating ALERTS_OUTPUT_TOPIC on Confluent Cloud")
    print("=" * 60 + "\n")
    create_output_topic()
    print("\n✅ Output topic setup complete!")
    print("=" * 60)

# Made with Bob
