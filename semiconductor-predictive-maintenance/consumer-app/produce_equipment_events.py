#!/usr/bin/env python3
"""
Producer script for semiconductor equipment sensor events.
Reads CSV data and produces to Kafka with current timestamps.

Usage:
    python produce_equipment_events.py --csv-file ../setup/data/test_equipment_anomalies.csv
"""

import argparse
import csv
import logging
import os
import sys
import time
from datetime import datetime, timezone, timedelta
from typing import Any, Dict, List, cast

from confluent_kafka.serialization import MessageField, SerializationContext, StringSerializer
from confluent_kafka.schema_registry import SchemaRegistryClient
from confluent_kafka.schema_registry.json_schema import JSONSerializer
from confluent_kafka import Producer
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
    stream=sys.stdout,
)

LOGGER = logging.getLogger("equipment-producer")


def require_env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise ValueError(f"Missing required environment variable: {name}")
    return value


def format_banner(title: str, width: int = 72, fill: str = "=") -> str:
    return f" {title} ".center(width, fill)


def build_producer() -> Producer:
    return Producer(
        {
            "bootstrap.servers": require_env("KAFKA_BOOTSTRAP_SERVERS"),
            "security.protocol": "SASL_SSL",
            "sasl.mechanism": "PLAIN",
            "sasl.username": require_env("KAFKA_API_KEY"),
            "sasl.password": require_env("KAFKA_API_SECRET"),
        }
    )


def build_schema_registry_client() -> SchemaRegistryClient:
    return SchemaRegistryClient(
        {
            "url": require_env("SCHEMA_REGISTRY_URL"),
            "basic.auth.user.info": (
                f"{require_env('SCHEMA_REGISTRY_API_KEY')}:{require_env('SCHEMA_REGISTRY_API_SECRET')}"
            ),
        }
    )


def load_equipment_event_schema() -> str:
    schema_path = os.path.normpath(
        os.path.join(os.path.dirname(__file__), "../setup/schemas/equipment-sensor-event.schema.json")
    )
    with open(schema_path, encoding="utf-8") as schema_file:
        return schema_file.read()


def event_to_dict(event: object, ctx: SerializationContext) -> Dict[str, Any]:
    return cast(Dict[str, Any], event)


def build_value_serializer() -> JSONSerializer:
    return JSONSerializer(
        load_equipment_event_schema(),
        build_schema_registry_client(),
        event_to_dict,
        conf={
            "auto.register.schemas": False,
            "use.latest.version": True,
        },
    )


def parse_timestamp(timestamp_str: str) -> datetime:
    if timestamp_str.endswith("Z"):
        timestamp_str = timestamp_str[:-1] + "+00:00"
    return datetime.fromisoformat(timestamp_str)


def adjust_timestamp_to_now(base_time: datetime, time_offset_seconds: int) -> int:
    adjusted_time = base_time + timedelta(seconds=time_offset_seconds)
    return int(adjusted_time.timestamp() * 1000)


def csv_row_to_event(row: Dict[str, str], base_time: datetime, time_offset: int) -> Dict[str, Any]:
    adjusted_event_time = adjust_timestamp_to_now(base_time, time_offset)

    event = {
        "eventId": row["eventId"],
        "eventType": row["eventType"],
        "eventTime": adjusted_event_time,
        "fabId": row["fabId"],
        "customerSiteId": row["customerSiteId"],
        "lineId": row["lineId"],
        "toolId": row["toolId"],
        "chamberId": row["chamberId"],
        "subsystemId": row["subsystemId"],
        "equipmentType": row["equipmentType"],
        "recipeId": row["recipeId"],
        "processStep": row["processStep"],
        "sensorType": row["sensorType"],
        "metricName": row["metricName"],
        "metricValue": float(row["metricValue"]),
        "metricUnit": row["metricUnit"],
        "operatingState": row["operatingState"],
        "baselineValue": float(row["baselineValue"]),
        "upperControlLimit": float(row["upperControlLimit"]),
        "lowerControlLimit": float(row["lowerControlLimit"]),
    }

    if row.get("maintenanceState"):
        event["maintenanceState"] = row["maintenanceState"]
    if row.get("alertCode"):
        event["alertCode"] = row["alertCode"]
    if row.get("severityHint"):
        event["severityHint"] = row["severityHint"]

    return event


def read_events_from_csv(csv_path: str) -> List[Dict[str, Any]]:
    events: List[Dict[str, Any]] = []
    base_time = datetime.now(timezone.utc)

    with open(csv_path, newline="", encoding="utf-8") as csv_file:
        reader = csv.DictReader(csv_file)
        required_columns = {
            "eventId",
            "eventType",
            "eventTime",
            "fabId",
            "customerSiteId",
            "lineId",
            "toolId",
            "chamberId",
            "subsystemId",
            "equipmentType",
            "recipeId",
            "processStep",
            "sensorType",
            "metricName",
            "metricValue",
            "metricUnit",
            "operatingState",
            "baselineValue",
            "upperControlLimit",
            "lowerControlLimit",
        }

        if reader.fieldnames is None:
            raise ValueError("CSV file has no header row")

        missing_columns = sorted(required_columns - set(reader.fieldnames))
        if missing_columns:
            raise ValueError(f"CSV file is missing required columns: {', '.join(missing_columns)}")

        time_offset = 0
        prev_time = None

        for row in reader:
            current_time = parse_timestamp(row.get("eventTime", ""))

            if prev_time is not None:
                time_diff_seconds = int((current_time - prev_time).total_seconds())
                time_offset += time_diff_seconds

            event = csv_row_to_event(row, base_time, time_offset)
            events.append(event)
            prev_time = current_time

    return events


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Produce semiconductor equipment sensor events from CSV to Kafka."
    )
    parser.add_argument(
        "--csv-file",
        dest="csv_file",
        required=True,
        help="Path to a CSV file containing equipment events.",
    )
    parser.add_argument(
        "--topic",
        dest="topic",
        default=None,
        help="Kafka topic to produce to (overrides KAFKA_TOPIC env var).",
    )
    parser.add_argument(
        "--send-delay",
        dest="send_delay",
        type=float,
        default=0.0,
        help="Optional delay in seconds between produced messages.",
    )
    return parser.parse_args()


def delivery_report(err, msg) -> None:
    if err is not None:
        LOGGER.error("❌ Delivery failed: %s", err)


def log_startup(topic: str, total_messages: int, csv_path: str) -> None:
    LOGGER.info(
        "\n%s\nProducing %s events to topic: %s\nSource: %s\n%s",
        format_banner("SEMICONDUCTOR EQUIPMENT PRODUCER"),
        total_messages,
        topic,
        csv_path,
        "=" * 72,
    )


def log_event_preview(index: int, total_events: int, payload: Dict[str, Any]) -> None:
    LOGGER.info(
        "[%d/%d] Event: %s | Tool: %s | Metric: %s | Value: %.2f",
        index,
        total_events,
        payload.get("eventId"),
        payload.get("toolId"),
        payload.get("metricName"),
        payload.get("metricValue"),
    )


def main() -> None:
    args = parse_args()
    topic = args.topic if args.topic else require_env("KAFKA_TOPIC")
    csv_path = args.csv_file
    send_delay_seconds = args.send_delay

    producer = build_producer()
    value_serializer = build_value_serializer()
    key_serializer = StringSerializer("utf_8")
    events = read_events_from_csv(csv_path)

    log_startup(topic, len(events), csv_path)

    for index, payload in enumerate(events, start=1):
        log_event_preview(index, len(events), payload)
        producer.produce(
            topic=topic,
            key=key_serializer(payload["toolId"]),
            value=value_serializer(payload, SerializationContext(topic, MessageField.VALUE)),
            callback=delivery_report,
        )
        producer.poll(0)

        if send_delay_seconds > 0 and index < len(events):
            time.sleep(send_delay_seconds)

    producer.flush()

    LOGGER.info("\n%s\nMessages sent: %s\n%s", format_banner("PRODUCER COMPLETE"), len(events), "=" * 72)
    LOGGER.info("\nNext steps:")
    LOGGER.info("1. Wait 1-2 minutes for Flink processing")
    LOGGER.info("2. Run: python consume_maintenance_alerts.py")
    LOGGER.info("3. Check for maintenance anomaly alerts\n")


if __name__ == "__main__":
    main()

# Made with Bob
