#!/usr/bin/env python3
"""
Check and display topic configuration
"""
import os
from confluent_kafka.admin import AdminClient, ConfigResource, ResourceType
from dotenv import load_dotenv

# Load environment variables
load_dotenv(dotenv_path='../config/.env')

def check_topic_config():
    """Check topic configuration"""
    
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
    
    for topic_name in topics:
        print(f"\n📊 Configuration for topic: {topic_name}")
        print("=" * 60)
        
        # Create ConfigResource for the topic
        resource = ConfigResource(ResourceType.TOPIC, topic_name)
        
        # Describe configuration
        fs = admin_client.describe_configs([resource])
        
        for res, f in fs.items():
            try:
                configs = f.result()
                
                # Display key configurations
                important_configs = [
                    'max.message.bytes',
                    'compression.type',
                    'retention.ms',
                    'segment.bytes',
                    'min.insync.replicas'
                ]
                
                for config_name in important_configs:
                    if config_name in configs:
                        config = configs[config_name]
                        print(f"  {config_name:25s}: {config.value}")
                        
            except Exception as e:
                print(f"  Error: {e}")

if __name__ == "__main__":
    print("🔍 Checking ICU Vitals Topic Configuration\n")
    check_topic_config()
    print("\n✅ Configuration check complete!")

# Made with Bob
