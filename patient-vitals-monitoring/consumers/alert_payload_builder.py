#!/usr/bin/env python3
"""
Build agent request payload from Kafka vitals alert messages.
Transforms alert data into format expected by watsonx Orchestrate agent.
"""

from typing import Any, Dict, Optional


def build_agent_request(alert_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Transform Kafka alert message into watsonx Orchestrate agent request payload.
    
    Args:
        alert_data: Deserialized alert message from icu.vitals.alerts topic
        
    Returns:
        Agent request payload with alert context and patient identifiers
    """
    # Extract core alert information
    alert_id = alert_data.get("alertId", "UNKNOWN")
    patient_id = alert_data.get("patientId", "UNKNOWN")
    mrn = alert_data.get("patientId", "UNKNOWN")  # Use patientId as MRN if not separate
    encounter_id = alert_data.get("encounterId")
    timestamp = alert_data.get("timestamp")
    alert_type = alert_data.get("alertType", "UNKNOWN")
    severity = alert_data.get("severity", "UNKNOWN")
    alert_message = alert_data.get("alertMessage", "")
    requires_immediate = alert_data.get("requiresImmediate", False)
    
    # Extract location
    location = alert_data.get("location", {})
    location_formatted = {
        "unit": location.get("unit", "UNKNOWN"),
        "room": location.get("room", "UNKNOWN"),
        "bed": location.get("bed", "UNKNOWN")
    }
    
    # Extract vitals - handle both nested structures
    vitals_data = alert_data.get("vitals", {})
    vitals_formatted = {}
    
    # Heart Rate
    if "heartRate" in vitals_data and vitals_data["heartRate"]:
        hr = vitals_data["heartRate"]
        vitals_formatted["heartRate"] = {
            "value": hr.get("value"),
            "unit": hr.get("unit", "bpm"),
            "status": hr.get("status", "unknown")
        }
    
    # Oxygen Saturation
    if "oxygenSaturation" in vitals_data and vitals_data["oxygenSaturation"]:
        o2 = vitals_data["oxygenSaturation"]
        vitals_formatted["oxygenSaturation"] = {
            "value": o2.get("value"),
            "unit": o2.get("unit", "%"),
            "status": o2.get("status", "unknown")
        }
    
    # Blood Pressure
    if "bloodPressure" in vitals_data and vitals_data["bloodPressure"]:
        bp = vitals_data["bloodPressure"]
        vitals_formatted["bloodPressure"] = {
            "systolic": bp.get("systolic"),
            "diastolic": bp.get("diastolic"),
            "unit": bp.get("unit", "mmHg"),
            "status": bp.get("status", "unknown")
        }
    
    # Temperature
    if "temperature" in vitals_data and vitals_data["temperature"]:
        temp = vitals_data["temperature"]
        vitals_formatted["temperature"] = {
            "value": temp.get("value"),
            "unit": temp.get("unit", "C"),
            "status": temp.get("status", "unknown")
        }
    
    # Respiratory Rate
    if "respiratoryRate" in vitals_data and vitals_data["respiratoryRate"]:
        rr = vitals_data["respiratoryRate"]
        vitals_formatted["respiratoryRate"] = {
            "value": rr.get("value"),
            "unit": rr.get("unit", "breaths/min"),
            "status": rr.get("status", "unknown")
        }
    
    # Extract threshold information
    thresholds = alert_data.get("thresholds", {})
    thresholds_formatted = {
        "parameter": thresholds.get("parameter", "unknown"),
        "currentValue": thresholds.get("currentValue"),
        "thresholdValue": thresholds.get("thresholdValue"),
        "direction": thresholds.get("direction", "unknown")
    }
    
    # Extract metadata
    metadata = alert_data.get("metadata", {})
    metadata_formatted = {
        "dataQuality": metadata.get("dataQuality", "unknown"),
        "signalStrength": metadata.get("signalStrength"),
        "consecutiveAnomalies": metadata.get("consecutiveAnomalies", 1)
    }
    
    # Build agent request payload
    agent_payload = {
        "alertId": alert_id,
        "patientId": patient_id,
        "mrn": mrn,
        "encounterId": encounter_id,
        "timestamp": timestamp,
        "alertType": alert_type,
        "severity": severity,
        "location": location_formatted,
        "vitals": vitals_formatted,
        "thresholds": thresholds_formatted,
        "deviceId": alert_data.get("deviceId"),
        "alertMessage": alert_message,
        "requiresImmediate": requires_immediate,
        "metadata": metadata_formatted,
        
        # Add context for agent
        "requestContext": {
            "source": "confluent-kafka",
            "topic": "icu.vitals.alerts",
            "requestType": "clinical_decision_support",
            "requiresPatientHistory": True,
            "requiresBaselineComparison": True,
            "requiresInterventionRecommendations": True
        }
    }
    
    return agent_payload


def format_alert_summary(alert_data: Dict[str, Any]) -> str:
    """
    Create human-readable summary of alert for logging.
    
    Args:
        alert_data: Alert message data
        
    Returns:
        Formatted summary string
    """
    patient_id = alert_data.get("patientId", "UNKNOWN")
    alert_type = alert_data.get("alertType", "UNKNOWN")
    severity = alert_data.get("severity", "UNKNOWN")
    
    location = alert_data.get("location", {})
    location_str = f"{location.get('unit', 'N/A')}-{location.get('room', 'N/A')}{location.get('bed', '')}"
    
    # Get the vital that triggered alert
    thresholds = alert_data.get("thresholds", {})
    parameter = thresholds.get("parameter", "unknown")
    current_value = thresholds.get("currentValue", "N/A")
    threshold_value = thresholds.get("thresholdValue", "N/A")
    direction = thresholds.get("direction", "N/A")
    
    return (
        f"{severity} {alert_type} | "
        f"Patient: {patient_id} | "
        f"Location: {location_str} | "
        f"{parameter}: {current_value} ({direction} threshold {threshold_value})"
    )


def extract_vital_value(alert_data: Dict[str, Any], vital_name: str) -> Optional[float]:
    """
    Extract specific vital sign value from alert data.
    
    Args:
        alert_data: Alert message data
        vital_name: Name of vital sign (e.g., 'heartRate', 'oxygenSaturation')
        
    Returns:
        Vital sign value or None if not present
    """
    vitals = alert_data.get("vitals", {})
    vital = vitals.get(vital_name, {})
    
    if not vital:
        return None
    
    return vital.get("value")


def get_alert_priority_score(alert_data: Dict[str, Any]) -> int:
    """
    Calculate numeric priority score for alert triage.
    Higher score = higher priority.
    
    Args:
        alert_data: Alert message data
        
    Returns:
        Priority score (0-100)
    """
    score = 0
    
    # Base score from severity
    severity = alert_data.get("severity", "MEDIUM")
    severity_scores = {
        "CRITICAL": 50,
        "HIGH": 30,
        "MEDIUM": 10
    }
    score += severity_scores.get(severity, 0)
    
    # Add points for immediate attention required
    if alert_data.get("requiresImmediate", False):
        score += 30
    
    # Add points for critical alert types
    alert_type = alert_data.get("alertType", "")
    critical_types = ["HYPOXEMIA", "BRADYCARDIA", "HYPERTENSIVE_CRISIS", "HYPOTENSION"]
    if alert_type in critical_types:
        score += 20
    
    # Reduce score for poor data quality
    metadata = alert_data.get("metadata", {})
    data_quality = metadata.get("dataQuality", "good")
    if data_quality == "poor":
        score -= 10
    elif data_quality == "fair":
        score -= 5
    
    return min(max(score, 0), 100)  # Clamp to 0-100


def validate_alert_data(alert_data: Dict[str, Any]) -> tuple[bool, Optional[str]]:
    """
    Validate that alert data has required fields for agent processing.
    
    Args:
        alert_data: Alert message data
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    required_fields = [
        "alertId",
        "patientId",
        "timestamp",
        "alertType",
        "severity",
        "location",
        "vitals",
        "alertMessage"
    ]
    
    for field in required_fields:
        if field not in alert_data or alert_data[field] is None:
            return False, f"Missing required field: {field}"
    
    # Validate location has required subfields
    location = alert_data.get("location", {})
    if not all(k in location for k in ["unit", "room", "bed"]):
        return False, "Location missing required subfields (unit, room, bed)"
    
    # Validate vitals is not empty
    vitals = alert_data.get("vitals", {})
    if not vitals or not any(vitals.values()):
        return False, "Vitals data is empty"
    
    return True, None


# Made with Bob