#!/usr/bin/env python3
"""
Update topic configuration to allow larger messages
"""
import os
from confluent_kafka.admin import AdminClient, ConfigResource, ResourceType
from dotenv import load_dotenv

# Load environment variables
load_dotenv(dotenv_path='../config/.env')

def update_topic_config():
    """Update topic configuration"""
    
    # Configure admin client
    admin_config = {
        'bootstrap.servers': os.getenv('BOOTSTRAP_SERVERS'),
        'security.protocol': 'SASL_SSL',
        'sasl.mechanisms': 'PLAIN',
        'sasl.username': os.getenv('SASL_USERNAME'),
        'sasl.password': os.getenv('SASL_PASSWORD'),
    }
    
    admin_client = AdminClient(admin_config)
    
    topics = [
        os.getenv('CRITICAL_VITALS_TOPIC', 'icu.vitals.critical'),
        os.getenv('STANDARD_VITALS_TOPIC', 'icu.vitals.standard'),
    ]
    
    # Update configuration for each topic
    for topic_name in topics:
        print(f"\n🔧 Updating configuration for topic: {topic_name}")
        
        # Create ConfigResource with new configuration
        resource = ConfigResource(
            ResourceType.TOPIC,
            topic_name,
            set_config={
                'max.message.bytes': '2097152',  # 2MB (increased from 1KB)
                'compression.type': 'gzip',
            }
        )
        
        # Alter configuration
        fs = admin_client.alter_configs([resource])
        
        for res, f in fs.items():
            try:
                f.result()
                print(f"  ✓ Successfully updated max.message.bytes to 2MB")
                print(f"  ✓ Successfully set compression.type to gzip")
            except Exception as e:
                print(f"  ✗ Error: {e}")

if __name__ == "__main__":
    print("🏥 Updating ICU Vitals Topic Configuration\n")
    update_topic_config()
    print("\n✅ Configuration update complete!")
    print("\nℹ️  You can now restart the producer with:")
    print("   python3 synthetic_vitals_producer.py")

# Made with Bob
