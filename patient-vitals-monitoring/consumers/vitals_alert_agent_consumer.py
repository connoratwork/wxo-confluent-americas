#!/usr/bin/env python3
"""
Dedicated vitals alert consumer that synchronously calls a watsonx Orchestrate agent,
validates the response, publishes the enriched response, and then commits offsets.

This consumer:
1. Consumes alerts from icu.vitals.alerts topic
2. Builds agent request with alert context
3. Calls watsonx Orchestrate agent for clinical decision support
4. Validates agent response
5. Publishes enriched alert to icu.vitals.alerts.enriched topic
6. Commits Kafka offset

Usage:
    python vitals_alert_agent_consumer.py
"""

from __future__ import annotations

import logging
import os
import sys
import time
from typing import Any, Dict, cast

from confluent_kafka import Consumer, KafkaError, KafkaException
from confluent_kafka.serialization import MessageField, SerializationContext, StringDeserializer
from confluent_kafka.schema_registry import SchemaRegistryClient
from confluent_kafka.schema_registry.json_schema import JSONDeserializer
from dotenv import load_dotenv
import json

from alert_payload_builder import (
    build_agent_request,
    format_alert_summary,
    get_alert_priority_score,
    validate_alert_data
)
from agent_response_validator import (
    validate_agent_response,
    check_clinical_completeness,
    AgentResponseValidationError
)
from enriched_alert_producer import (
    build_enriched_alert_producer,
    get_enriched_alerts_topic,
    publish_enriched_alert_sync,
    create_enriched_alert_payload,
    format_enriched_alert_summary,
    validate_enriched_alert_before_publish
)
from wxo_healthcare_client import call_agent_sync

load_dotenv(dotenv_path='../config/.env')

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
    stream=sys.stdout,
)

LOGGER = logging.getLogger("vitals-alert-agent-consumer")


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


def build_schema_registry_client() -> SchemaRegistryClient:
    """Build Schema Registry client."""
    return SchemaRegistryClient({
        "url": require_env("SCHEMA_REGISTRY_URL"),
        "basic.auth.user.info": f"{require_env('SCHEMA_REGISTRY_API_KEY')}:{require_env('SCHEMA_REGISTRY_API_SECRET')}"
    })


def build_json_deserializer(schema_registry_client: SchemaRegistryClient) -> JSONDeserializer:
    """Build JSON Schema deserializer for alert messages."""
    # JSONDeserializer will fetch the schema from registry using the schema ID in the message
    return JSONDeserializer(
        schema_str='{}',  # Placeholder - actual schema fetched from registry via schema ID
        schema_registry_client=schema_registry_client,
        from_dict=lambda obj, ctx: obj  # Pass through the dict as-is
    )


def build_consumer() -> Consumer:
    """Build Kafka consumer for vitals alerts."""
    config = build_kafka_common_config()
    config.update({
        "group.id": os.getenv("ALERT_CONSUMER_GROUP_ID", "vitals-alert-agent-consumer-group"),
        "auto.offset.reset": os.getenv("KAFKA_AUTO_OFFSET_RESET", "earliest"),
        "enable.auto.commit": False,  # Manual commit after successful processing
        "session.timeout.ms": 45000,
        "max.poll.interval.ms": 300000,  # 5 minutes for agent processing
    })
    return Consumer(config)


def format_banner(title: str, width: int = 80, fill: str = "=") -> str:
    """Format a banner for logging."""
    return f" {title} ".center(width, fill)


def log_startup(input_topic: str, output_topic: str, agent_name: str) -> None:
    """Log startup information."""
    LOGGER.info(
        "\n%s\nInput topic  : %s\nOutput topic : %s\nAgent        : %s\n%s",
        format_banner("VITALS ALERT AGENT CONSUMER"),
        input_topic,
        output_topic,
        agent_name,
        "=" * 80,
    )


def log_alert_received(message: Any, alert_data: Dict[str, Any], priority_score: int) -> None:
    """Log alert reception details."""
    LOGGER.info(
        "\n%s\n%s\nPriority     : %d/100\nKafka        : partition=%s offset=%s\n%s",
        format_banner("1. ALERT RECEIVED", fill="-"),
        format_alert_summary(alert_data),
        priority_score,
        message.partition(),
        message.offset(),
        "-" * 80,
    )


def log_agent_processing(agent_name: str) -> None:
    """Log agent processing status."""
    LOGGER.info(
        "\n%s\nAgent        : %s\nStatus       : Analyzing alert with patient history from watsonx.data\n%s",
        format_banner("2. AGENT ANALYZING", fill="-"),
        agent_name,
        "-" * 80,
    )


def log_agent_response_received(processing_time: float) -> None:
    """Log agent response reception."""
    LOGGER.info(
        "\n%s\nStatus       : Agent response received and validated\nProcessing   : %.2f seconds\n%s",
        format_banner("3. DECISION READY", fill="-"),
        processing_time,
        "-" * 80,
    )


def log_agent_decision(enriched_alert: Dict[str, Any]) -> None:
    """Log agent decision details."""
    decision = enriched_alert.get("agentDecision", {})
    risk_level = decision.get("riskLevel", "UNKNOWN")
    confidence = decision.get("confidenceScore", 0.0)
    
    actions = decision.get("recommendedActions", [])
    LOGGER.info(
        "Risk Level   : %s\nConfidence   : %.2f",
        risk_level,
        confidence
    )
    
    if actions:
        LOGGER.info("Recommended Actions:")
        for action in actions[:3]:  # Show first 3 actions
            LOGGER.info(
                "  [%d] %s (%s): %s",
                action.get("priority", 0),
                action.get("timeframe", "UNKNOWN"),
                action.get("action", "")[:60] + "..." if len(action.get("action", "")) > 60 else action.get("action", "")
            )
    
    # Log clinical insights
    insights = decision.get("clinicalInsights", [])
    if insights:
        LOGGER.info("Clinical Insights:")
        for insight in insights[:2]:  # Show first 2 insights
            LOGGER.info("  • %s", insight[:80] + "..." if len(insight) > 80 else insight)
    
    # Log notifications
    notifications = enriched_alert.get("notifications", [])
    if notifications:
        LOGGER.info("Notifications: %d care team members to be notified", len(notifications))


def log_publish_success(enriched_alert: Dict[str, Any], topic: str) -> None:
    """Log successful publication."""
    LOGGER.info(
        "\n%s\n%s\nOutput topic : %s\nStatus       : Published successfully\n%s",
        format_banner("4. ENRICHED ALERT PUBLISHED", fill="-"),
        format_enriched_alert_summary(enriched_alert),
        topic,
        "-" * 80,
    )


def log_processing_error(message: Any, error: Exception) -> None:
    """Log processing error."""
    LOGGER.error(
        "\n%s\nKafka        : partition=%s offset=%s\nError        : %s\nType         : %s\n%s",
        format_banner("PROCESSING ERROR", fill="!"),
        message.partition(),
        message.offset(),
        str(error),
        type(error).__name__,
        "!" * 80,
    )


def process_alert_message(
    message: Any,
    producer: Any,
    agent_name: str,
    key_deserializer: StringDeserializer,
    value_deserializer: JSONDeserializer
) -> bool:
    """
    Process a single alert message through the agent pipeline.
    
    Args:
        message: Kafka message
        producer: Kafka producer for enriched alerts
        agent_name: Name of watsonx agent
        key_deserializer: Key deserializer
        value_deserializer: Avro deserializer for alert data
        
    Returns:
        True if processing succeeded, False otherwise
    """
    input_topic = os.getenv("ALERTS_INPUT_TOPIC", "icu.vitals.alerts")
    
    try:
        # Deserialize message
        raw_value = message.value()
        if raw_value is None:
            LOGGER.warning("Skipping empty message at offset=%s", message.offset())
            return True  # Skip but don't fail
        
        # Deserialize key
        _message_key = key_deserializer(
            message.key(),
            SerializationContext(input_topic, MessageField.KEY),
        )
        
        # Deserialize value (Avro with Schema Registry)
        alert_data_raw = value_deserializer(
            raw_value,
            SerializationContext(input_topic, MessageField.VALUE)
        )
        
        if alert_data_raw is None:
            LOGGER.warning("Skipping null-deserialized message at offset=%s", message.offset())
            return True
        
        # Cast to Dict for type safety
        alert_data = cast(Dict[str, Any], alert_data_raw)
        
        # Validate alert data
        is_valid, error_msg = validate_alert_data(alert_data)
        if not is_valid:
            LOGGER.error("Invalid alert data: %s", error_msg)
            return False
        
        # Calculate priority
        priority_score = get_alert_priority_score(alert_data)
        
        # Log alert reception
        log_alert_received(message, alert_data, priority_score)
        
        # Build agent request
        agent_request = build_agent_request(alert_data)
        
        # Call agent
        log_agent_processing(agent_name)
        start_time = time.time()
        agent_response = call_agent_sync(agent_request)
        processing_time = time.time() - start_time
        
        # Validate agent response
        validated_response = validate_agent_response(agent_response)
        log_agent_response_received(processing_time)
        
        # Check clinical completeness (warnings only)
        warnings = check_clinical_completeness(validated_response)
        if warnings:
            LOGGER.warning("Clinical completeness warnings: %s", ", ".join(warnings))
        
        # Create enriched alert payload
        enriched_alert = create_enriched_alert_payload(
            alert_data,
            validated_response,
            processing_time
        )
        
        # Log decision
        log_agent_decision(enriched_alert)
        
        # Validate before publishing
        validate_enriched_alert_before_publish(enriched_alert)
        
        # Publish enriched alert
        output_topic = get_enriched_alerts_topic()
        publish_enriched_alert_sync(producer, enriched_alert)
        log_publish_success(enriched_alert, output_topic)
        
        return True
        
    except AgentResponseValidationError as e:
        LOGGER.error("Agent response validation failed: %s", str(e))
        return False
    except Exception as e:
        log_processing_error(message, e)
        return False


def main() -> None:
    """Main entry point."""
    input_topic = os.getenv("ALERTS_INPUT_TOPIC", "icu.vitals.alerts")
    output_topic = get_enriched_alerts_topic()
    agent_name = os.getenv("WXO_AGENT_ID_OR_NAME", "icu-vitals-alert-analyzer")
    
    # Build consumer and producer
    consumer = build_consumer()
    producer = build_enriched_alert_producer()
    key_deserializer = StringDeserializer("utf_8")
    
    # Build Schema Registry client and Avro deserializer
    schema_registry_client = build_schema_registry_client()
    value_deserializer = build_json_deserializer(schema_registry_client)
    
    # Subscribe to input topic
    consumer.subscribe([input_topic])
    log_startup(input_topic, output_topic, agent_name)
    
    # Statistics
    total_processed = 0
    total_succeeded = 0
    total_failed = 0
    
    try:
        while True:
            message = consumer.poll(1.0)
            
            if message is None:
                continue
            
            if message.error():
                if message.error().code() == KafkaError._PARTITION_EOF:
                    continue
                raise KafkaException(message.error())
            
            # Process message
            total_processed += 1
            success = process_alert_message(message, producer, agent_name, key_deserializer, value_deserializer)
            
            if success:
                total_succeeded += 1
                # Commit offset after successful processing
                consumer.commit(message=message)
                LOGGER.info(
                    "✓ Offset committed | Stats: processed=%d succeeded=%d failed=%d",
                    total_processed,
                    total_succeeded,
                    total_failed
                )
            else:
                total_failed += 1
                LOGGER.error(
                    "✗ Processing failed, offset NOT committed | Stats: processed=%d succeeded=%d failed=%d",
                    total_processed,
                    total_succeeded,
                    total_failed
                )
                # Optionally: commit anyway to skip bad messages
                # consumer.commit(message=message)
                
    except KeyboardInterrupt:
        LOGGER.info("\n%s", format_banner("SHUTDOWN REQUESTED", fill="-"))
    except Exception as e:
        LOGGER.error("Fatal error: %s", str(e), exc_info=True)
    finally:
        # Cleanup
        LOGGER.info(
            "\n%s\nTotal Processed : %d\nSucceeded       : %d\nFailed          : %d\n%s",
            format_banner("FINAL STATISTICS", fill="="),
            total_processed,
            total_succeeded,
            total_failed,
            "=" * 80
        )
        producer.flush()
        consumer.close()
        LOGGER.info("Consumer closed successfully")


if __name__ == "__main__":
    main()

# Made with Bob