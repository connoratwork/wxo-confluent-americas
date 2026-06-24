from __future__ import annotations

import logging
import os
import sys
from pathlib import Path
from typing import Any, Dict

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from confluent_kafka import Consumer, KafkaError, KafkaException
from dotenv import load_dotenv

from config import get_agent_response_topic, get_base_url, get_consumer_group_id, require_env
from record_builder import build_issue_record, build_record_id
from sms_sender import build_sms_message, send_sms
from shared.db import initialize_database, list_issue_records, upsert_issue_record

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
    stream=sys.stdout,
)

LOGGER = logging.getLogger("demo-portal-record-consumer")


def build_consumer() -> Consumer:
    return Consumer(
        {
            "bootstrap.servers": require_env("KAFKA_BOOTSTRAP_SERVERS"),
            "security.protocol": "SASL_SSL",
            "sasl.mechanism": "PLAIN",
            "sasl.username": require_env("KAFKA_API_KEY"),
            "sasl.password": require_env("KAFKA_API_SECRET"),
            "group.id": get_consumer_group_id(),
            "auto.offset.reset": os.getenv("KAFKA_AUTO_OFFSET_RESET", "latest"),
            "enable.auto.commit": False,
        }
    )


def next_sequence_number() -> int:
    existing = list_issue_records(limit=1000)
    if not existing:
        return 10001
    numeric_ids = []
    for record in existing:
        try:
            numeric_ids.append(int(record.record_id.split("-")[1]))
        except Exception:
            continue
    return (max(numeric_ids) + 1) if numeric_ids else 10001


def parse_message_value(raw_value: bytes) -> Dict[str, Any]:
    import json

    payload = json.loads(raw_value.decode("utf-8"))
    if not isinstance(payload, dict):
        raise ValueError("Expected JSON object payload from fab.maintenance.agent.responses")
    return payload


def main() -> None:
    initialize_database()
    topic = get_agent_response_topic()
    consumer = build_consumer()
    consumer.subscribe([topic])

    LOGGER.info("Demo portal notification consumer started")
    LOGGER.info("Listening on topic: %s", topic)

    try:
        while True:
            message = consumer.poll(1.0)

            if message is None:
                continue

            if message.error():
                if message.error().code() == KafkaError._PARTITION_EOF:
                    continue
                raise KafkaException(message.error())

            try:
                payload = parse_message_value(message.value())
                record_id = build_record_id(next_sequence_number())
                deep_link_url = f"{get_base_url()}/issues/{record_id}"

                record = build_issue_record(payload, record_id=record_id, deep_link_url=deep_link_url, source_topic=topic)
                sms_message = build_sms_message(
                    record_id=record.record_id,
                    tool_id=record.tool_id,
                    urgency_level=record.urgency_level,
                    deep_link_url=record.deep_link_url,
                )
                record.sms_message = sms_message
                record.notification_status = send_sms(sms_message)

                upsert_issue_record(record)

                LOGGER.info(
                    "Created issue record %s for tool=%s anomaly=%s urgency=%s",
                    record.record_id,
                    record.tool_id,
                    record.anomaly_type,
                    record.urgency_level,
                )

                consumer.commit(message=message)
            except Exception as exc:
                LOGGER.exception("Failed to process enriched response: %s", exc)
    except KeyboardInterrupt:
        LOGGER.info("Shutting down demo portal notification consumer")
    finally:
        consumer.close()


if __name__ == "__main__":
    main()

# Made with Bob
