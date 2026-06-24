from __future__ import annotations

import logging
import os

LOGGER = logging.getLogger("demo-portal-sms")


def build_sms_message(record_id: str, tool_id: str, urgency_level: str, deep_link_url: str) -> str:
    return (
        f"{urgency_level} anomaly detected on {tool_id}. "
        f"Record {record_id} created. Review: {deep_link_url}"
    )


def send_sms(message: str) -> str:
    mode = os.getenv("SMS_MODE", "simulated").lower()

    if mode == "simulated":
        LOGGER.info("SIMULATED SMS: %s", message)
        return "SIMULATED_SENT"

    if mode == "twilio":
        LOGGER.warning("Twilio mode selected but not implemented yet. Falling back to simulated send.")
        LOGGER.info("SIMULATED SMS: %s", message)
        return "SIMULATED_SENT"

    LOGGER.warning("Unknown SMS_MODE=%s. Falling back to simulated send.", mode)
    LOGGER.info("SIMULATED SMS: %s", message)
    return "SIMULATED_SENT"

# Made with Bob
