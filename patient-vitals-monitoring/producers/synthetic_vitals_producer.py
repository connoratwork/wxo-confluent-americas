#!/usr/bin/env python3
"""
Synthetic ICU Vitals Producer
Generates realistic ICU patient vital signs data for both critical and standard topics.
"""

import json
import os
import random
import time
import uuid
from datetime import datetime, timezone
from typing import Dict, List, Optional
import logging
from dataclasses import dataclass, asdict

from confluent_kafka import Producer
from confluent_kafka.serialization import StringSerializer, SerializationContext, MessageField
from confluent_kafka.schema_registry import SchemaRegistryClient
from confluent_kafka.schema_registry.json_schema import JSONSerializer
from dotenv import load_dotenv
from faker import Faker
import colorlog

# Load environment variables
load_dotenv(dotenv_path='../config/.env')

# Configure colored logging
handler = colorlog.StreamHandler()
handler.setFormatter(colorlog.ColoredFormatter(
    '%(log_color)s%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    log_colors={
        'DEBUG': 'cyan',
        'INFO': 'green',
        'WARNING': 'yellow',
        'ERROR': 'red',
        'CRITICAL': 'red,bg_white',
    }
))

logger = colorlog.getLogger(__name__)
logger.addHandler(handler)
logger.setLevel(os.getenv('LOG_LEVEL', 'INFO'))

fake = Faker()


@dataclass
class PatientProfile:
    """Represents a simulated ICU patient"""
    patient_id: str
    encounter_id: str
    device_id: str
    location: Dict[str, str]
    baseline_vitals: Dict[str, float]
    condition: str  # normal, deteriorating, critical, recovering


class VitalsGenerator:
    """Generates realistic vital signs with configurable anomalies"""
    
    def __init__(self, anomaly_rate: float = 0.05):
        self.anomaly_rate = anomaly_rate
        
    def generate_heart_rate(self, baseline: float = 75, condition: str = "normal") -> Dict:
        """Generate heart rate with realistic variation"""
        if condition == "critical":
            value = random.gauss(baseline * 1.5, 15)
        elif condition == "deteriorating":
            value = random.gauss(baseline * 1.2, 10)
        else:
            value = random.gauss(baseline, 5)
        
        # Add occasional anomalies
        if random.random() < self.anomaly_rate:
            value = random.choice([random.uniform(35, 45), random.uniform(120, 150)])
        
        value = max(30, min(200, value))
        
        status = "normal"
        if value < 40:
            status = "critical"
        elif value < 60:
            status = "low"
        elif value > 120:
            status = "critical"
        elif value > 100:
            status = "high"
        
        return {
            "value": round(value, 1),
            "unit": "bpm",
            "status": status,
            "source": random.choice(["ECG", "pulse_oximeter"])
        }
    
    def generate_oxygen_saturation(self, baseline: float = 98, condition: str = "normal") -> Dict:
        """Generate oxygen saturation"""
        if condition == "critical":
            value = random.gauss(baseline - 10, 3)
        elif condition == "deteriorating":
            value = random.gauss(baseline - 5, 2)
        else:
            value = random.gauss(baseline, 1)
        
        if random.random() < self.anomaly_rate:
            value = random.uniform(85, 92)
        
        value = max(70, min(100, value))
        
        status = "normal"
        if value < 90:
            status = "critical"
        elif value < 95:
            status = "low"
        
        return {
            "value": round(value, 1),
            "unit": "%",
            "status": status,
            "fiO2": random.choice([21, 30, 40, 50, 60, 100])
        }
    
    def generate_blood_pressure(self, systolic_baseline: float = 120, 
                               diastolic_baseline: float = 80, 
                               condition: str = "normal") -> Dict:
        """Generate blood pressure"""
        if condition == "critical":
            systolic = random.gauss(systolic_baseline * 1.3, 15)
            diastolic = random.gauss(diastolic_baseline * 1.2, 10)
        elif condition == "deteriorating":
            systolic = random.gauss(systolic_baseline * 1.15, 10)
            diastolic = random.gauss(diastolic_baseline * 1.1, 8)
        else:
            systolic = random.gauss(systolic_baseline, 8)
            diastolic = random.gauss(diastolic_baseline, 5)
        
        if random.random() < self.anomaly_rate:
            systolic = random.choice([random.uniform(85, 95), random.uniform(180, 200)])
            diastolic = random.choice([random.uniform(50, 60), random.uniform(110, 130)])
        
        systolic = max(60, min(250, systolic))
        diastolic = max(40, min(150, diastolic))
        mean = (systolic + 2 * diastolic) / 3
        
        status = "normal"
        if systolic < 90 or diastolic < 60:
            status = "critical"
        elif systolic < 100 or diastolic < 70:
            status = "low"
        elif systolic > 180 or diastolic > 110:
            status = "critical"
        elif systolic > 140 or diastolic > 90:
            status = "high"
        
        return {
            "systolic": round(systolic, 1),
            "diastolic": round(diastolic, 1),
            "mean": round(mean, 1),
            "unit": "mmHg",
            "status": status,
            "method": random.choice(["invasive", "non-invasive"])
        }
    
    def generate_temperature(self, baseline: float = 37.0, condition: str = "normal") -> Dict:
        """Generate body temperature"""
        if condition == "critical":
            value = random.gauss(baseline + 2, 0.5)
        elif condition == "deteriorating":
            value = random.gauss(baseline + 1, 0.3)
        else:
            value = random.gauss(baseline, 0.2)
        
        if random.random() < self.anomaly_rate:
            value = random.choice([random.uniform(35, 36), random.uniform(39, 40)])
        
        value = max(34, min(42, value))
        
        status = "normal"
        if value < 35 or value > 39:
            status = "critical"
        elif value < 36 or value > 38:
            status = "high" if value > 38 else "low"
        
        return {
            "value": round(value, 1),
            "unit": "C",
            "status": status,
            "site": random.choice(["oral", "tympanic", "temporal", "core"])
        }
    
    def generate_respiratory_rate(self, baseline: float = 16, condition: str = "normal") -> Dict:
        """Generate respiratory rate"""
        if condition == "critical":
            value = random.gauss(baseline * 1.5, 4)
        elif condition == "deteriorating":
            value = random.gauss(baseline * 1.2, 3)
        else:
            value = random.gauss(baseline, 2)
        
        if random.random() < self.anomaly_rate:
            value = random.choice([random.uniform(6, 10), random.uniform(28, 35)])
        
        value = max(4, min(50, value))
        
        status = "normal"
        if value < 8 or value > 30:
            status = "critical"
        elif value < 12 or value > 24:
            status = "high" if value > 24 else "low"
        
        return {
            "value": round(value, 1),
            "unit": "breaths/min",
            "status": status,
            "ventilationMode": random.choice(["spontaneous", "assisted", "CPAP"])
        }
    
    def generate_end_tidal_co2(self, baseline: float = 38, condition: str = "normal") -> Dict:
        """Generate end-tidal CO2"""
        if condition == "critical":
            value = random.gauss(baseline * 1.3, 5)
        elif condition == "deteriorating":
            value = random.gauss(baseline * 1.15, 3)
        else:
            value = random.gauss(baseline, 2)
        
        value = max(20, min(60, value))
        
        status = "normal"
        if value < 30 or value > 50:
            status = "critical"
        elif value < 35 or value > 45:
            status = "high" if value > 45 else "low"
        
        return {
            "value": round(value, 1),
            "unit": "mmHg",
            "status": status
        }


class ICUVitalsProducer:
    """Produces synthetic ICU vitals to Kafka topics"""
    
    def __init__(self):
        self.bootstrap_servers = os.getenv('BOOTSTRAP_SERVERS')
        self.sasl_username = os.getenv('SASL_USERNAME')
        self.sasl_password = os.getenv('SASL_PASSWORD')
        self.critical_topic = os.getenv('CRITICAL_VITALS_TOPIC', 'icu.vitals.critical')
        self.standard_topic = os.getenv('STANDARD_VITALS_TOPIC', 'icu.vitals.standard')
        
        self.num_patients = int(os.getenv('NUM_PATIENTS', '10'))
        self.critical_interval = int(os.getenv('CRITICAL_VITALS_INTERVAL', '3'))
        self.standard_interval = int(os.getenv('STANDARD_VITALS_INTERVAL', '30'))
        self.anomaly_rate = float(os.getenv('ANOMALY_RATE', '0.05'))
        
        self.vitals_generator = VitalsGenerator(self.anomaly_rate)
        self.patients = self._initialize_patients()
        
        # Configure Kafka producer
        self.producer_config = {
            'bootstrap.servers': self.bootstrap_servers,
            'security.protocol': 'SASL_SSL',
            'sasl.mechanisms': 'PLAIN',
            'sasl.username': self.sasl_username,
            'sasl.password': self.sasl_password,
            'client.id': f'icu-vitals-producer-{uuid.uuid4()}',
            'compression.type': 'gzip',  # Enable compression to reduce message size
            'linger.ms': 100,  # Batch messages for better compression
            'batch.size': 16384,  # Batch size in bytes
        }
        
        self.producer = Producer(self.producer_config)
        self.string_serializer = StringSerializer('utf_8')
        
        logger.info(f"Initialized producer for {self.num_patients} patients")
        logger.info(f"Critical vitals interval: {self.critical_interval}s")
        logger.info(f"Standard vitals interval: {self.standard_interval}s")
    
    def _initialize_patients(self) -> List[PatientProfile]:
        """Initialize simulated patient profiles"""
        patients = []
        icu_units = ["ICU-A", "ICU-B", "ICU-C", "CCU"]
        conditions = ["normal"] * 6 + ["deteriorating"] * 3 + ["critical"] * 1
        
        for i in range(self.num_patients):
            unit = random.choice(icu_units)
            room = f"{random.randint(100, 199)}"
            bed = random.choice(["A", "B"])
            
            patient = PatientProfile(
                patient_id=f"MRN{random.randint(100000, 999999)}",
                encounter_id=f"ENC{uuid.uuid4().hex[:8].upper()}",
                device_id=f"MON{random.randint(1000, 9999)}",
                location={
                    "unit": unit,
                    "room": room,
                    "bed": bed
                },
                baseline_vitals={
                    "heart_rate": random.uniform(65, 85),
                    "spo2": random.uniform(96, 99),
                    "systolic": random.uniform(110, 130),
                    "diastolic": random.uniform(70, 85),
                    "temperature": random.uniform(36.5, 37.2),
                    "respiratory_rate": random.uniform(14, 18),
                    "etco2": random.uniform(35, 40)
                },
                condition=random.choice(conditions)
            )
            patients.append(patient)
            logger.info(f"Patient {patient.patient_id} - {unit} {room}{bed} - Condition: {patient.condition}")
        
        return patients
    
    def _delivery_report(self, err, msg):
        """Kafka delivery callback"""
        if err is not None:
            logger.error(f'Message delivery failed: {err}')
        else:
            logger.debug(f'Message delivered to {msg.topic()} [{msg.partition()}] @ offset {msg.offset()}')
    
    def generate_critical_vitals(self, patient: PatientProfile) -> Dict:
        """Generate critical vitals message"""
        return {
            "patientId": patient.patient_id,
            "encounterId": patient.encounter_id,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "deviceId": patient.device_id,
            "location": patient.location,
            "criticalVitals": {
                "heartRate": self.vitals_generator.generate_heart_rate(
                    patient.baseline_vitals["heart_rate"], 
                    patient.condition
                ),
                "oxygenSaturation": self.vitals_generator.generate_oxygen_saturation(
                    patient.baseline_vitals["spo2"],
                    patient.condition
                ),
                "bloodPressure": self.vitals_generator.generate_blood_pressure(
                    patient.baseline_vitals["systolic"],
                    patient.baseline_vitals["diastolic"],
                    patient.condition
                )
            },
            "metadata": {
                "dataQuality": random.choice(["good"] * 8 + ["fair"] * 2),
                "signalStrength": random.randint(85, 100)
            }
        }
    
    def generate_standard_vitals(self, patient: PatientProfile) -> Dict:
        """Generate standard vitals message"""
        return {
            "patientId": patient.patient_id,
            "encounterId": patient.encounter_id,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "deviceId": patient.device_id,
            "location": patient.location,
            "standardVitals": {
                "temperature": self.vitals_generator.generate_temperature(
                    patient.baseline_vitals["temperature"],
                    patient.condition
                ),
                "respiratoryRate": self.vitals_generator.generate_respiratory_rate(
                    patient.baseline_vitals["respiratory_rate"],
                    patient.condition
                ),
                "endTidalCO2": self.vitals_generator.generate_end_tidal_co2(
                    patient.baseline_vitals["etco2"],
                    patient.condition
                )
            },
            "metadata": {
                "dataQuality": random.choice(["good"] * 8 + ["fair"] * 2),
                "batteryLevel": random.randint(60, 100)
            }
        }
    
    def produce_critical_vitals(self):
        """Produce critical vitals for all patients"""
        for patient in self.patients:
            message = self.generate_critical_vitals(patient)
            
            try:
                self.producer.produce(
                    topic=self.critical_topic,
                    key=self.string_serializer(patient.patient_id),
                    value=json.dumps(message).encode('utf-8'),
                    on_delivery=self._delivery_report
                )
                logger.debug(f"Produced critical vitals for {patient.patient_id}")
            except Exception as e:
                logger.error(f"Failed to produce critical vitals: {e}")
        
        self.producer.poll(0)
    
    def produce_standard_vitals(self):
        """Produce standard vitals for all patients"""
        for patient in self.patients:
            message = self.generate_standard_vitals(patient)
            
            try:
                self.producer.produce(
                    topic=self.standard_topic,
                    key=self.string_serializer(patient.patient_id),
                    value=json.dumps(message).encode('utf-8'),
                    on_delivery=self._delivery_report
                )
                logger.debug(f"Produced standard vitals for {patient.patient_id}")
            except Exception as e:
                logger.error(f"Failed to produce standard vitals: {e}")
        
        self.producer.poll(0)
    
    def run(self):
        """Main producer loop"""
        logger.info("Starting ICU Vitals Producer...")
        logger.info(f"Critical topic: {self.critical_topic}")
        logger.info(f"Standard topic: {self.standard_topic}")
        
        critical_counter = 0
        standard_counter = 0
        last_standard_time = time.time()
        
        try:
            while True:
                current_time = time.time()
                
                # Produce critical vitals
                self.produce_critical_vitals()
                critical_counter += self.num_patients
                
                # Produce standard vitals at longer intervals
                if current_time - last_standard_time >= self.standard_interval:
                    self.produce_standard_vitals()
                    standard_counter += self.num_patients
                    last_standard_time = current_time
                
                # Occasionally update patient conditions
                if critical_counter % (self.num_patients * 20) == 0:
                    self._update_patient_conditions()
                
                # Log statistics
                if critical_counter % (self.num_patients * 10) == 0:
                    logger.info(f"Produced {critical_counter} critical vitals, {standard_counter} standard vitals")
                
                time.sleep(self.critical_interval)
                
        except KeyboardInterrupt:
            logger.info("Shutting down producer...")
        finally:
            self.producer.flush()
            logger.info(f"Final stats - Critical: {critical_counter}, Standard: {standard_counter}")
    
    def _update_patient_conditions(self):
        """Randomly update patient conditions to simulate changes"""
        for patient in self.patients:
            if random.random() < 0.1:  # 10% chance of condition change
                old_condition = patient.condition
                if patient.condition == "normal":
                    patient.condition = random.choice(["normal", "deteriorating"])
                elif patient.condition == "deteriorating":
                    patient.condition = random.choice(["normal", "deteriorating", "critical"])
                elif patient.condition == "critical":
                    patient.condition = random.choice(["critical", "deteriorating"])
                
                if old_condition != patient.condition:
                    logger.info(f"Patient {patient.patient_id} condition changed: {old_condition} -> {patient.condition}")


def main():
    """Main entry point"""
    producer = ICUVitalsProducer()
    producer.run()


if __name__ == "__main__":
    main()

# Made with Bob
