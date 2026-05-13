#!/usr/bin/env python3
"""
Kafka producer for publishing enriched vitals alerts with agent decisions.
Handles serialization and delivery confirmation.
"""

import json
import os
from typing import Any, Dict, Optional

from confluent_kafka import Producer
from confluent_kafka.schema_registry import SchemaRegistryClient
from confluent_kafka.schema_registry.json_schema import JSONSerializer
from confluent_kafka.serialization import MessageField, SerializationContext, StringSerializer


def require_env(name: str) -> str:
    """Get required environment variable or raise error."""
    value = os.getenv(name)
    if not value:
        raise ValueError(f"Missing required environment variable: {name}")
    return value


def build_kafka_common_config() -> Dict[str, Any]:
    """Build common Kafka configuration."""
    return {
        "bootstrap.servers": require_env("BOOTSTRAP_SERVERS"),
        "security.protocol": "SASL_SSL",
        "sasl.mechanisms": "PLAIN",
        "sasl.username": require_env("SASL_USERNAME"),
        "sasl.password": require_env("SASL_PASSWORD"),
    }


def build_enriched_alert_producer() -> Producer:
    """
    Create Kafka producer for enriched alerts.
    
    Returns:
        Configured Kafka producer instance
    """
    config = build_kafka_common_config()
    config.update({
        "client.id": "vitals-alert-agent-producer",
        "acks": "all",  # Wait for all replicas
        "retries": 3,
        "max.in.flight.requests.per.connection": 1,  # Ensure ordering
        "compression.type": "snappy",
    })
    return Producer(config)


def build_schema_registry_client() -> SchemaRegistryClient:
    """Create Schema Registry client."""
    return SchemaRegistryClient({
        "url": require_env("SCHEMA_REGISTRY_URL"),
        "basic.auth.user.info": (
            f"{require_env('SCHEMA_REGISTRY_API_KEY')}:{require_env('SCHEMA_REGISTRY_API_SECRET')}"
        ),
    })


def load_enriched_alert_schema() -> str:
    """Load enriched alert response schema."""
    schema_path = os.path.normpath(
        os.path.join(
            os.path.dirname(__file__),
            "../schemas/vitals-alert-agent-response.schema.json"
        )
    )
    with open(schema_path, encoding="utf-8") as schema_file:
        return schema_file.read()


def enriched_alert_to_dict(obj: Dict[str, Any], ctx: SerializationContext) -> Dict[str, Any]:
    """Serialization function for enriched alerts."""
    return obj


def build_value_serializer() -> JSONSerializer:
    """Build JSON serializer for enriched alerts."""
    return JSONSerializer(
        load_enriched_alert_schema(),
        schema_registry_client=build_schema_registry_client(),
        to_dict=enriched_alert_to_dict,
    )


def get_enriched_alerts_topic() -> str:
    """Get enriched alerts output topic name."""
    return os.getenv("ALERTS_OUTPUT_TOPIC", "icu.vitals.alerts.enriched")


def delivery_callback(err, msg):
    """
    Callback for message delivery confirmation.
    
    Args:
        err: Error if delivery failed
        msg: Message that was delivered
    """
    if err is not None:
        print(f"[ERROR] Message delivery failed: {err}")
    else:
        print(
            f"[SUCCESS] Enriched alert delivered to {msg.topic()} "
            f"[partition={msg.partition()}, offset={msg.offset()}]"
        )


def publish_enriched_alert(
    producer: Producer,
    enriched_alert: Dict[str, Any],
    key: Optional[str] = None
) -> None:
    """
    Publish enriched alert to Kafka topic.
    
    Args:
        producer: Kafka producer instance
        enriched_alert: Enriched alert payload with agent decision
        key: Optional message key (defaults to alertId)
    """
    topic = get_enriched_alerts_topic()
    
    # Use alertId as key if not provided
    if key is None:
        key = enriched_alert.get("alertId", "unknown")
    
    # Serialize key
    key_serializer = StringSerializer("utf_8")
    serialized_key = key_serializer(key, SerializationContext(topic, MessageField.KEY))
    
    # Serialize value as JSON (without schema registry for now - can be enhanced)
    serialized_value = json.dumps(enriched_alert, ensure_ascii=False).encode("utf-8")
    
    # Produce message
    producer.produce(
        topic=topic,
        key=serialized_key,
        value=serialized_value,
        on_delivery=delivery_callback
    )
    
    # Trigger delivery reports
    producer.poll(0)


def publish_enriched_alert_sync(
    producer: Producer,
    enriched_alert: Dict[str, Any],
    key: Optional[str] = None,
    timeout: float = 10.0
) -> None:
    """
    Publish enriched alert and wait for delivery confirmation.
    
    Args:
        producer: Kafka producer instance
        enriched_alert: Enriched alert payload with agent decision
        key: Optional message key (defaults to alertId)
        timeout: Maximum time to wait for delivery (seconds)
    """
    publish_enriched_alert(producer, enriched_alert, key)
    
    # Wait for delivery
    remaining = producer.flush(timeout)
    if remaining > 0:
        raise RuntimeError(f"Failed to deliver {remaining} messages within {timeout}s")


def format_enriched_alert_summary(enriched_alert: Dict[str, Any]) -> str:
    """
    Create human-readable summary of enriched alert for logging.
    
    Args:
        enriched_alert: Enriched alert payload
        
    Returns:
        Formatted summary string
    """
    alert_id = enriched_alert.get("alertId", "UNKNOWN")
    patient_id = enriched_alert.get("patientId", "UNKNOWN")
    
    decision = enriched_alert.get("agentDecision", {})
    risk_level = decision.get("riskLevel", "UNKNOWN")
    confidence = decision.get("confidenceScore", 0.0)
    
    actions = decision.get("recommendedActions", [])
    action_count = len(actions)
    
    notifications = enriched_alert.get("notifications", [])
    notification_count = len(notifications)
    
    return (
        f"Alert: {alert_id} | "
        f"Patient: {patient_id} | "
        f"Risk: {risk_level} (confidence: {confidence:.2f}) | "
        f"Actions: {action_count} | "
        f"Notifications: {notification_count}"
    )


def create_enriched_alert_payload(
    original_alert: Dict[str, Any],
    agent_response: Dict[str, Any],
    processing_time: float
) -> Dict[str, Any]:
    """
    Combine original alert with agent response into enriched alert payload.
    
    Args:
        original_alert: Original alert from Kafka
        agent_response: Agent's clinical decision response
        processing_time: Time taken to process (seconds)
        
    Returns:
        Complete enriched alert payload
    """
    from datetime import datetime, timezone
    
    # Build enriched alert
    enriched_alert = {
        "alertId": original_alert.get("alertId"),
        "patientId": original_alert.get("patientId"),
        "mrn": original_alert.get("patientId"),  # Use patientId as MRN if not separate
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "originalAlert": original_alert,
    }
    
    # Add agent response fields
    if "agentDecision" in agent_response:
        enriched_alert["agentDecision"] = agent_response["agentDecision"]
    
    if "patientContext" in agent_response:
        enriched_alert["patientContext"] = agent_response["patientContext"]
    
    if "notifications" in agent_response:
        enriched_alert["notifications"] = agent_response["notifications"]
    
    # Add processing metadata
    enriched_alert["processingMetadata"] = {
        "agentVersion": os.getenv("WXO_AGENT_VERSION", "1.0.0"),
        "agentId": os.getenv("WXO_AGENT_ID_OR_NAME", "unknown"),
        "processingTime": processing_time,
        "timestamp": datetime.now(timezone.utc).isoformat()
    }
    
    # Add data sources from agent response if available
    if "processingMetadata" in agent_response:
        agent_metadata = agent_response["processingMetadata"]
        if "dataSourcesQueried" in agent_metadata:
            enriched_alert["processingMetadata"]["dataSourcesQueried"] = agent_metadata["dataSourcesQueried"]
        if "toolsUsed" in agent_metadata:
            enriched_alert["processingMetadata"]["toolsUsed"] = agent_metadata["toolsUsed"]
    
    return enriched_alert


def validate_enriched_alert_before_publish(enriched_alert: Dict[str, Any]) -> bool:
    """
    Quick validation before publishing to ensure critical fields are present.
    
    Args:
        enriched_alert: Enriched alert payload
        
    Returns:
        True if valid for publishing
        
    Raises:
        ValueError: If critical fields are missing
    """
    required_fields = ["alertId", "patientId", "timestamp", "originalAlert", "agentDecision"]
    
    for field in required_fields:
        if field not in enriched_alert:
            raise ValueError(f"Enriched alert missing required field: {field}")
    
    # Validate agentDecision has minimum required fields
    decision = enriched_alert["agentDecision"]
    if not isinstance(decision, dict):
        raise ValueError("agentDecision must be a dictionary")
    
    decision_required = ["riskLevel", "confidenceScore", "recommendedActions"]
    for field in decision_required:
        if field not in decision:
            raise ValueError(f"agentDecision missing required field: {field}")
    
    return True


# Made with Bob