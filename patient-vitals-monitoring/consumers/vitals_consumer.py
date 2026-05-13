#!/usr/bin/env python3
"""
Generic Consumer for ICU Vitals Data
Consumes vitals messages from Confluent Kafka topics produced by synthetic_vitals_producer.py
Supports both critical and standard vitals topics.
"""

import os
import json
import signal
import sys
from datetime import datetime
from confluent_kafka import Consumer, KafkaError, KafkaException
from dotenv import load_dotenv

# Load environment variables
load_dotenv(dotenv_path='../config/.env')

# Global flag for graceful shutdown
running = True


def signal_handler(sig, frame):
    """Handle shutdown signals gracefully"""
    global running
    print("\n[INFO] Shutdown signal received. Closing consumer...")
    running = False


class VitalsConsumer:
    """Generic consumer for ICU vitals data"""
    
    def __init__(self, topic_name, consumer_group_id="vitals-consumer-group"):
        """
        Initialize the vitals consumer
        
        Args:
            topic_name: Kafka topic to consume from
            consumer_group_id: Consumer group ID for offset management
        """
        self.topic_name = topic_name
        self.consumer_group_id = consumer_group_id
        self.message_count = 0
        
        # Configure consumer
        self.consumer_config = {
            'bootstrap.servers': os.getenv('BOOTSTRAP_SERVERS'),
            'security.protocol': 'SASL_SSL',
            'sasl.mechanisms': 'PLAIN',
            'sasl.username': os.getenv('SASL_USERNAME'),
            'sasl.password': os.getenv('SASL_PASSWORD'),
            'group.id': self.consumer_group_id,
            'auto.offset.reset': 'earliest',  # Start from beginning if no offset
            'enable.auto.commit': True,
            'auto.commit.interval.ms': 5000,
            'session.timeout.ms': 45000,
        }
        
        # Create consumer instance
        self.consumer = Consumer(self.consumer_config)
        
    def process_critical_vitals(self, message):
        """Process critical vitals message"""
        self.message_count += 1
        
        # Extract key information
        patient_id = message.get('patientId', 'Unknown')
        encounter_id = message.get('encounterId', 'Unknown')
        device_id = message.get('deviceId', 'Unknown')
        timestamp = message.get('timestamp', 'Unknown')
        location = message.get('location', {})
        
        # Extract critical vitals
        critical_vitals = message.get('criticalVitals', {})
        heart_rate = critical_vitals.get('heartRate', {})
        oxygen_sat = critical_vitals.get('oxygenSaturation', {})
        blood_pressure = critical_vitals.get('bloodPressure', {})
        
        # Extract metadata
        metadata = message.get('metadata', {})
        
        # Print formatted output
        print(f"\n{'='*80}")
        print(f"🔴 CRITICAL VITALS - Message #{self.message_count}")
        print(f"{'='*80}")
        print(f"Patient ID:        {patient_id}")
        print(f"Encounter ID:      {encounter_id}")
        print(f"Device ID:         {device_id}")
        print(f"Timestamp:         {timestamp}")
        print(f"Location:          {location.get('unit', 'N/A')} - Room {location.get('room', 'N/A')}{location.get('bed', '')}")
        
        print(f"\n🫀 Critical Vital Signs:")
        
        # Heart Rate
        hr_value = heart_rate.get('value', 'N/A')
        hr_status = heart_rate.get('status', 'unknown')
        hr_unit = heart_rate.get('unit', 'bpm')
        hr_source = heart_rate.get('source', 'N/A')
        status_icon = "🔴" if hr_status == "critical" else "🟡" if hr_status in ["high", "low"] else "🟢"
        print(f"  {status_icon} Heart Rate:      {hr_value} {hr_unit} [{hr_status.upper()}] (Source: {hr_source})")
        
        # Oxygen Saturation
        spo2_value = oxygen_sat.get('value', 'N/A')
        spo2_status = oxygen_sat.get('status', 'unknown')
        spo2_unit = oxygen_sat.get('unit', '%')
        fio2 = oxygen_sat.get('fiO2', 'N/A')
        status_icon = "🔴" if spo2_status == "critical" else "🟡" if spo2_status == "low" else "🟢"
        print(f"  {status_icon} O2 Saturation:   {spo2_value}{spo2_unit} [{spo2_status.upper()}] (FiO2: {fio2}%)")
        
        # Blood Pressure
        bp_systolic = blood_pressure.get('systolic', 'N/A')
        bp_diastolic = blood_pressure.get('diastolic', 'N/A')
        bp_mean = blood_pressure.get('mean', 'N/A')
        bp_status = blood_pressure.get('status', 'unknown')
        bp_method = blood_pressure.get('method', 'N/A')
        status_icon = "🔴" if bp_status == "critical" else "🟡" if bp_status in ["high", "low"] else "🟢"
        print(f"  {status_icon} Blood Pressure:  {bp_systolic}/{bp_diastolic} mmHg (MAP: {bp_mean}) [{bp_status.upper()}]")
        print(f"                     Method: {bp_method}")
        
        # Metadata
        print(f"\n📊 Data Quality:")
        print(f"  Quality:           {metadata.get('dataQuality', 'N/A')}")
        print(f"  Signal Strength:   {metadata.get('signalStrength', 'N/A')}%")
        
        print(f"{'='*80}")
    
    def process_standard_vitals(self, message):
        """Process standard vitals message"""
        self.message_count += 1
        
        # Extract key information
        patient_id = message.get('patientId', 'Unknown')
        encounter_id = message.get('encounterId', 'Unknown')
        device_id = message.get('deviceId', 'Unknown')
        timestamp = message.get('timestamp', 'Unknown')
        location = message.get('location', {})
        
        # Extract standard vitals
        standard_vitals = message.get('standardVitals', {})
        temperature = standard_vitals.get('temperature', {})
        respiratory = standard_vitals.get('respiratoryRate', {})
        etco2 = standard_vitals.get('endTidalCO2', {})
        
        # Extract metadata
        metadata = message.get('metadata', {})
        
        # Print formatted output
        print(f"\n{'='*80}")
        print(f"🟢 STANDARD VITALS - Message #{self.message_count}")
        print(f"{'='*80}")
        print(f"Patient ID:        {patient_id}")
        print(f"Encounter ID:      {encounter_id}")
        print(f"Device ID:         {device_id}")
        print(f"Timestamp:         {timestamp}")
        print(f"Location:          {location.get('unit', 'N/A')} - Room {location.get('room', 'N/A')}{location.get('bed', '')}")
        
        print(f"\n🌡️  Standard Vital Signs:")
        
        # Temperature
        temp_value = temperature.get('value', 'N/A')
        temp_status = temperature.get('status', 'unknown')
        temp_unit = temperature.get('unit', 'C')
        temp_site = temperature.get('site', 'N/A')
        status_icon = "🔴" if temp_status == "critical" else "🟡" if temp_status in ["high", "low"] else "🟢"
        print(f"  {status_icon} Temperature:     {temp_value}°{temp_unit} [{temp_status.upper()}] (Site: {temp_site})")
        
        # Respiratory Rate
        rr_value = respiratory.get('value', 'N/A')
        rr_status = respiratory.get('status', 'unknown')
        rr_unit = respiratory.get('unit', 'breaths/min')
        vent_mode = respiratory.get('ventilationMode', 'N/A')
        status_icon = "🔴" if rr_status == "critical" else "🟡" if rr_status in ["high", "low"] else "🟢"
        print(f"  {status_icon} Respiratory:     {rr_value} {rr_unit} [{rr_status.upper()}]")
        print(f"                     Ventilation: {vent_mode}")
        
        # End-Tidal CO2
        etco2_value = etco2.get('value', 'N/A')
        etco2_status = etco2.get('status', 'unknown')
        etco2_unit = etco2.get('unit', 'mmHg')
        status_icon = "🔴" if etco2_status == "critical" else "🟡" if etco2_status in ["high", "low"] else "🟢"
        print(f"  {status_icon} End-Tidal CO2:   {etco2_value} {etco2_unit} [{etco2_status.upper()}]")
        
        # Metadata
        print(f"\n📊 Device Status:")
        print(f"  Data Quality:      {metadata.get('dataQuality', 'N/A')}")
        print(f"  Battery Level:     {metadata.get('batteryLevel', 'N/A')}%")
        
        print(f"{'='*80}")
    
    def process_message(self, message):
        """
        Process a consumed message - routes to appropriate handler
        
        Args:
            message: Deserialized message data
        """
        # Determine message type based on content
        if 'criticalVitals' in message:
            self.process_critical_vitals(message)
        elif 'standardVitals' in message:
            self.process_standard_vitals(message)
        else:
            # Fallback for unknown format
            self.message_count += 1
            print(f"\n{'='*80}")
            print(f"⚠️  UNKNOWN FORMAT - Message #{self.message_count}")
            print(f"{'='*80}")
            print(json.dumps(message, indent=2))
            print(f"{'='*80}")
        
    def consume(self):
        """Start consuming messages from the topic"""
        try:
            # Subscribe to topic
            self.consumer.subscribe([self.topic_name])
            print(f"[INFO] Subscribed to topic: {self.topic_name}")
            print(f"[INFO] Consumer group: {self.consumer_group_id}")
            print(f"[INFO] Waiting for messages... (Press Ctrl+C to stop)\n")
            
            # Consume messages
            while running:
                msg = self.consumer.poll(timeout=1.0)
                
                if msg is None:
                    continue
                    
                if msg.error():
                    if msg.error().code() == KafkaError._PARTITION_EOF:
                        # End of partition, not an error
                        continue
                    else:
                        print(f"[ERROR] Consumer error: {msg.error()}")
                        continue
                
                try:
                    # Deserialize JSON message
                    message_data = json.loads(msg.value().decode('utf-8'))
                    
                    # Process the message
                    self.process_message(message_data)
                    
                except json.JSONDecodeError as e:
                    print(f"[ERROR] Failed to decode JSON: {e}")
                    print(f"[DEBUG] Raw message: {msg.value()}")
                except Exception as e:
                    print(f"[ERROR] Failed to process message: {e}")
                    print(f"[DEBUG] Raw message: {msg.value()}")
                    
        except KeyboardInterrupt:
            print("\n[INFO] Interrupted by user")
        except Exception as e:
            print(f"[ERROR] Unexpected error: {e}")
        finally:
            # Clean up
            print(f"\n[INFO] Total messages consumed: {self.message_count}")
            print("[INFO] Closing consumer...")
            self.consumer.close()
            print("[INFO] Consumer closed successfully")


def main():
    """Main entry point"""
    # Register signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Get topic name from environment or use default
    topic_name = os.getenv('STANDARD_VITALS_TOPIC', 'icu.vitals.standard')
    
    # Allow override via command line argument
    if len(sys.argv) > 1:
        topic_name = sys.argv[1]
    
    # Get consumer group ID from environment or use default
    consumer_group_id = os.getenv('CONSUMER_GROUP_ID', 'vitals-consumer-group')
    
    # Allow override via command line argument
    if len(sys.argv) > 2:
        consumer_group_id = sys.argv[2]
    
    print(f"""
╔══════════════════════════════════════════════════════════════════════════════╗
║                     ICU Vitals Consumer - Starting                           ║
╚══════════════════════════════════════════════════════════════════════════════╝
    """)
    
    # Create and run consumer
    consumer = VitalsConsumer(topic_name, consumer_group_id)
    consumer.consume()


if __name__ == "__main__":
    main()

# Made with Bob
