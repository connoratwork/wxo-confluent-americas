import argparse
import json
import logging
import os
import sys
from typing import Any, Dict, List, Optional, cast

from confluent_kafka.serialization import MessageField, SerializationContext, StringDeserializer
from confluent_kafka.schema_registry import SchemaRegistryClient
from confluent_kafka.schema_registry.json_schema import JSONDeserializer
from confluent_kafka import Consumer, KafkaError, KafkaException
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
    stream=sys.stdout,
)

LOGGER = logging.getLogger("fraud-consumer")


def require_env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise ValueError(f"Missing required environment variable: {name}")
    return value


def build_kafka_common_config() -> Dict[str, Any]:
    return {
        "bootstrap.servers": require_env("KAFKA_BOOTSTRAP_SERVERS"),
        "security.protocol": "SASL_SSL",
        "sasl.mechanism": "PLAIN",
        "sasl.username": require_env("KAFKA_API_KEY"),
        "sasl.password": require_env("KAFKA_API_SECRET"),
    }


def build_consumer() -> Consumer:
    config = build_kafka_common_config()
    config.update(
        {
            "group.id": os.getenv("KAFKA_GROUP_ID", "bank-fraud-cp-consumer-group"),
            "auto.offset.reset": os.getenv("KAFKA_AUTO_OFFSET_RESET", "earliest"),
            "enable.auto.commit": False,
        }
    )
    return Consumer(config)


def build_schema_registry_client() -> SchemaRegistryClient:
    return SchemaRegistryClient(
        {
            "url": require_env("SCHEMA_REGISTRY_URL"),
            "basic.auth.user.info": (
                f"{require_env('SCHEMA_REGISTRY_API_KEY')}:{require_env('SCHEMA_REGISTRY_API_SECRET')}"
            ),
        }
    )


def load_transaction_json_schema() -> str:
    schema_path = os.path.normpath(
        os.path.join(os.path.dirname(__file__), "../confluent-setup/schemas/card-present-transaction.schema.json")
    )
    with open(schema_path, encoding="utf-8") as schema_file:
        return schema_file.read()


def transaction_from_dict(data: object, ctx: SerializationContext) -> Dict[str, Any]:
    return cast(Dict[str, Any], data)


def build_value_deserializer() -> JSONDeserializer:
    return JSONDeserializer(
        load_transaction_json_schema(),
        from_dict=transaction_from_dict,
    )


def format_banner(title: str, width: int = 72, fill: str = "=") -> str:
    return f" {title} ".center(width, fill)


def format_kafka_timestamp(message) -> str:
    timestamp_type, timestamp_value = message.timestamp()
    if timestamp_type == 0 or timestamp_value is None:
        return "not available"
    return str(timestamp_value)


def log_startup(topic: str) -> None:
    LOGGER.info(
        "\n%s\nTopic      : %s\nGroup ID   : %s\nOffset Mode: %s\n%s",
        format_banner("KAFKA CONSUMER STARTED"),
        topic,
        os.getenv("KAFKA_GROUP_ID", "bank-fraud-cp-consumer-group"),
        os.getenv("KAFKA_AUTO_OFFSET_RESET", "earliest"),
        "=" * 72,
    )


def log_consumed_message(message, payload: Dict[str, Any]) -> None:
    pretty_payload = json.dumps(payload, indent=2, sort_keys=True)
    LOGGER.info(
        "\n%s\nTopic      : %s\nPartition  : %s\nOffset     : %s\nKey        : %s\nTimestamp  : %s\n%s\n%s\n%s",
        format_banner("MESSAGE RECEIVED"),
        message.topic(),
        message.partition(),
        message.offset(),
        message.key().decode("utf-8", errors="replace") if message.key() else "null",
        format_kafka_timestamp(message),
        format_banner("PAYLOAD", fill="-"),
        pretty_payload,
        "=" * 72,
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Consume fraud transaction messages from Kafka."
    )
    parser.add_argument(
        "--topic",
        dest="topic",
        default=None,
        help="Kafka topic to consume from (overrides KAFKA_TOPIC env var).",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    topic = args.topic if args.topic else require_env("KAFKA_TOPIC")
    consumer = build_consumer()
    value_deserializer = build_value_deserializer()
    key_deserializer = StringDeserializer("utf_8")

    consumer.subscribe([topic])
    log_startup(topic)

    try:
        while True:
            message = consumer.poll(1.0)

            if message is None:
                continue

            if message.error():
                if message.error().code() == KafkaError._PARTITION_EOF:
                    continue
                raise KafkaException(message.error())

            raw_value = message.value()
            if raw_value is None:
                LOGGER.warning("Skipping empty message at offset=%s", message.offset())
                consumer.commit(message=message)
                continue

            try:
                payload = value_deserializer(raw_value, SerializationContext(topic, MessageField.VALUE))
                if payload is None:
                    LOGGER.warning("Skipping null-deserialized message at offset=%s", message.offset())
                    consumer.commit(message=message)
                    continue

                typed_payload = cast(Dict[str, Any], payload)
                log_consumed_message(message, typed_payload)
                consumer.commit(message=message)
                LOGGER.info(
                    "%s\nTopic      : %s\nPartition  : %s\nOffset     : %s\n%s",
                    format_banner("OFFSET COMMITTED", fill="-"),
                    message.topic(),
                    message.partition(),
                    message.offset(),
                    "=" * 72,
                )
            except Exception:
                raw_key = message.key()
                decoded_key = (
                    key_deserializer(raw_key, SerializationContext(topic, MessageField.KEY))
                    if raw_key is not None
                    else None
                )
                LOGGER.exception(
                    "\n%s\nTopic      : %s\nPartition  : %s\nOffset     : %s\nKey        : %s\nRaw Value(bytes): %s\n%s",
                    format_banner("INVALID JSON-REGISTRY MESSAGE", fill="!"),
                    message.topic(),
                    message.partition(),
                    message.offset(),
                    decoded_key if decoded_key is not None else "null",
                    raw_value.hex(),
                    "!" * 72,
                )
                consumer.commit(message=message)
    except KeyboardInterrupt:
        LOGGER.info("\n%s\n%s", format_banner("SHUTDOWN REQUESTED", fill="-"), "=" * 72)
    finally:
        consumer.close()


if __name__ == "__main__":
    main()

# Made with Bob
