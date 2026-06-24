from __future__ import annotations

import os

from dotenv import load_dotenv

load_dotenv()


def require_env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise ValueError(f"Missing required environment variable: {name}")
    return value


def get_base_url() -> str:
    return os.getenv("BASE_URL", "http://localhost:5001").rstrip("/")


def get_agent_response_topic() -> str:
    return os.getenv("AGENT_RESPONSE_TOPIC", "fab.maintenance.agent.responses")


def get_consumer_group_id() -> str:
    return os.getenv("DEMO_PORTAL_CONSUMER_GROUP_ID", "demo-portal-record-consumer-group")


def get_sms_mode() -> str:
    return os.getenv("SMS_MODE", "simulated").lower()

# Made with Bob
