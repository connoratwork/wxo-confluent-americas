#!/usr/bin/env python3
"""
Test script to verify consumer configuration and connectivity
"""

import os
import sys
from dotenv import load_dotenv
from confluent_kafka import Consumer, KafkaError

# Load environment variables
load_dotenv(dotenv_path='../config/.env')


def test_kafka_connection():
    """Test basic Kafka connectivity"""
    print("\n[TEST] Testing Kafka connection...")
    
    try:
        consumer_config = {
            'bootstrap.servers': os.getenv('BOOTSTRAP_SERVERS'),
            'security.protocol': 'SASL_SSL',
            'sasl.mechanisms': 'PLAIN',
            'sasl.username': os.getenv('SASL_USERNAME'),
            'sasl.password': os.getenv('SASL_PASSWORD'),
            'group.id': 'test-consumer-group',
            'auto.offset.reset': 'earliest',
        }
        
        consumer = Consumer(consumer_config)
        
        # Get cluster metadata
        metadata = consumer.list_topics(timeout=10)
        
        print(f"✓ Successfully connected to Kafka cluster")
        print(f"  Cluster ID: {metadata.cluster_id}")
        print(f"  Broker count: {len(metadata.brokers)}")
        print(f"  Topic count: {len(metadata.topics)}")
        
        # List topics
        print(f"\n  Available topics:")
        for topic in sorted(metadata.topics.keys()):
            if not topic.startswith('_'):  # Skip internal topics
                print(f"    - {topic}")
        
        consumer.close()
        return True
        
    except Exception as e:
        print(f"✗ Kafka connection failed: {e}")
        return False


def test_environment_variables():
    """Test that all required environment variables are set"""
    print("\n[TEST] Checking environment variables...")
    
    required_vars = [
        'BOOTSTRAP_SERVERS',
        'SASL_USERNAME',
        'SASL_PASSWORD',
    ]
    
    optional_vars = [
        'CRITICAL_VITALS_TOPIC',
        'STANDARD_VITALS_TOPIC',
        'CONSUMER_GROUP_ID',
    ]
    
    missing_vars = []
    for var in required_vars:
        value = os.getenv(var)
        if not value:
            missing_vars.append(var)
            print(f"✗ {var}: NOT SET")
        else:
            # Mask sensitive values
            if 'KEY' in var or 'SECRET' in var or 'PASSWORD' in var:
                display_value = value[:4] + '...' + value[-4:] if len(value) > 8 else '***'
            else:
                display_value = value
            print(f"✓ {var}: {display_value}")
    
    # Check optional vars
    print(f"\n  Optional variables:")
    for var in optional_vars:
        value = os.getenv(var)
        if value:
            print(f"  ✓ {var}: {value}")
        else:
            print(f"  - {var}: Not set (will use default)")
    
    if missing_vars:
        print(f"\n✗ Missing required environment variables: {', '.join(missing_vars)}")
        return False
    
    print(f"\n✓ All required environment variables are set")
    return True


def test_topic_exists(topic_name):
    """Test if a specific topic exists"""
    print(f"\n[TEST] Checking if topic '{topic_name}' exists...")
    
    try:
        consumer_config = {
            'bootstrap.servers': os.getenv('BOOTSTRAP_SERVERS'),
            'security.protocol': 'SASL_SSL',
            'sasl.mechanisms': 'PLAIN',
            'sasl.username': os.getenv('SASL_USERNAME'),
            'sasl.password': os.getenv('SASL_PASSWORD'),
            'group.id': 'test-consumer-group',
        }
        
        consumer = Consumer(consumer_config)
        metadata = consumer.list_topics(timeout=10)
        
        if topic_name in metadata.topics:
            topic_metadata = metadata.topics[topic_name]
            print(f"✓ Topic '{topic_name}' exists")
            print(f"  Partitions: {len(topic_metadata.partitions)}")
            consumer.close()
            return True
        else:
            print(f"✗ Topic '{topic_name}' does not exist")
            print(f"  Available topics: {', '.join([t for t in metadata.topics.keys() if not t.startswith('_')])}")
            consumer.close()
            return False
            
    except Exception as e:
        print(f"✗ Failed to check topic: {e}")
        return False


def main():
    """Run all tests"""
    print("""
╔══════════════════════════════════════════════════════════════════════════════╗
║                     Consumer Configuration Test                              ║
╚══════════════════════════════════════════════════════════════════════════════╝
    """)
    
    results = []
    
    # Test environment variables
    results.append(("Environment Variables", test_environment_variables()))
    
    # Test Kafka connection
    results.append(("Kafka Connection", test_kafka_connection()))
    
    # Test topics
    critical_topic = os.getenv('CRITICAL_VITALS_TOPIC', 'icu.vitals.critical')
    standard_topic = os.getenv('STANDARD_VITALS_TOPIC', 'icu.vitals.standard')
    
    results.append((f"Critical Topic ({critical_topic})", test_topic_exists(critical_topic)))
    results.append((f"Standard Topic ({standard_topic})", test_topic_exists(standard_topic)))
    
    # Summary
    print("\n" + "="*80)
    print("TEST SUMMARY")
    print("="*80)
    
    all_passed = True
    for test_name, passed in results:
        status = "✓ PASSED" if passed else "✗ FAILED"
        print(f"{test_name:40} {status}")
        if not passed:
            all_passed = False
    
    print("="*80)
    
    if all_passed:
        print("\n✓ All tests passed! Consumer is ready to use.")
        print("\nRun the consumer with:")
        print(f"  python vitals_consumer.py {standard_topic}")
        print(f"  python vitals_consumer.py {critical_topic}")
        return 0
    else:
        print("\n✗ Some tests failed. Please check your configuration.")
        print("\nCommon issues:")
        print("  - Verify .env file exists in ../config/")
        print("  - Check Confluent Cloud credentials")
        print("  - Ensure topics are created (run producer first)")
        return 1


if __name__ == "__main__":
    sys.exit(main())

# Made with Bob
