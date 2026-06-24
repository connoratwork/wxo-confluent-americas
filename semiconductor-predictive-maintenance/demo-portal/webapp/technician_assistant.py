from __future__ import annotations

import os
import sys
from pathlib import Path
import logging
from typing import Any, Dict, Tuple

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SEMICONDUCTOR_ROOT = PROJECT_ROOT.parent
CONSUMER_APP_PATH = SEMICONDUCTOR_ROOT / "consumer-app"

for candidate in (PROJECT_ROOT, SEMICONDUCTOR_ROOT, CONSUMER_APP_PATH):
    candidate_str = str(candidate)
    if candidate_str not in sys.path:
        sys.path.insert(0, candidate_str)

from shared.models import IssueRecord
from orchestrate_client import call_agent_sync, build_agent_url, build_chat_request, build_headers


LOGGER = logging.getLogger("demo-portal-technician-assistant")


def build_issue_context(record: IssueRecord) -> Dict[str, Any]:
    return {
        "recordId": record.record_id,
        "sourceAlertId": record.source_alert_id,
        "toolId": record.tool_id,
        "chamberId": record.chamber_id,
        "subsystemId": record.subsystem_id,
        "anomalyType": record.anomaly_type,
        "severity": record.severity,
        "urgencyLevel": record.urgency_level,
        "urgencyScore": record.urgency_score,
        "likelyCause": record.likely_cause,
        "failureMode": record.failure_mode,
        "operationalRisk": record.operational_risk,
        "downtimeRecommendation": record.downtime_recommendation,
        "escalationRequired": record.escalation_required,
        "recommendedActions": record.recommended_actions,
        "technicianSummary": record.technician_summary,
        "explanation": record.explanation,
        "notificationStatus": record.notification_status,
        "siteId": record.site_id,
        "lineId": record.line_id,
        "workOrderType": record.work_order_type,
        "assetClass": record.asset_class,
    }


def answer_question_with_local_fallback(record: IssueRecord, question: str) -> str:
    normalized = question.strip().lower()

    if not normalized:
        return "Please enter a technician question."

    if "inspect first" in normalized or "check first" in normalized:
        return (
            f"Start with the {record.subsystem_id} on tool {record.tool_id}. "
            f"The likely cause is {record.likely_cause.lower()}. "
            f"First inspect the components most directly tied to the reported failure mode: "
            f"{record.failure_mode.lower()}."
        )

    if "planned downtime" in normalized or "can this wait" in normalized:
        return (
            f"The current downtime recommendation is {record.downtime_recommendation}. "
            f"Urgency is {record.urgency_level} with score {record.urgency_score}. "
            f"Based on the current record, this should be handled according to that recommendation."
        )

    if "parts" in normalized or "bring" in normalized or "spares" in normalized:
        return (
            f"Bring likely replacement parts and inspection tools associated with {record.subsystem_id}. "
            f"Given the suspected issue ({record.failure_mode.lower()}), prepare the standard service kit, "
            f"relevant wear components, and any calibration or verification tools needed after maintenance."
        )

    if "remote engineering" in normalized or "tell engineering" in normalized or "escalate" in normalized:
        return (
            f"Tell remote engineering that record {record.record_id} was created for tool {record.tool_id}, "
            f"anomaly {record.anomaly_type}, severity {record.severity}, likely cause {record.likely_cause.lower()}, "
            f"and operational risk {record.operational_risk.lower()}."
        )

    if "summary" in normalized or "what's going on" in normalized or "what is happening" in normalized:
        return record.technician_summary

    return (
        f"For record {record.record_id}, the current likely cause is {record.likely_cause.lower()}, "
        f"the failure mode is {record.failure_mode.lower()}, and the recommended actions are: "
        f"{', '.join(record.recommended_actions) if record.recommended_actions else 'no actions listed'}."
    )


def answer_question(record: IssueRecord, question: str) -> Tuple[str, str, str]:
    agent_ref = os.getenv("WXO_TECHNICIAN_AGENT_ID_OR_NAME", "").strip()
    if not agent_ref:
        LOGGER.info(
            "Technician Q&A fallback used: no WXO technician agent configured for record=%s",
            record.record_id,
        )
        return (
            answer_question_with_local_fallback(record, question),
            "local-fallback",
            "Local fallback assistant",
        )

    original_agent_ref = os.getenv("WXO_AGENT_ID_OR_NAME")
    try:
        os.environ["WXO_AGENT_ID_OR_NAME"] = agent_ref
        payload = {
            "issueContext": build_issue_context(record),
            "technicianQuestion": question,
        }
        try:
            response = call_agent_sync(payload, thread_id=record.record_id)
        except ValueError as exc:
            if "Agent returned non-JSON content:" not in str(exc):
                raise
            import requests
            raw_response = requests.post(
                build_agent_url(),
                headers=build_headers(),
                json=build_chat_request(payload, thread_id=record.record_id),
                timeout=float(os.getenv("WXO_TIMEOUT_SECONDS", "60")),
            )
            raw_response.raise_for_status()
            raw_json = raw_response.json()
            choices = raw_json.get("choices")
            if isinstance(choices, list) and choices:
                first_choice = choices[0]
                if isinstance(first_choice, dict):
                    message = first_choice.get("message")
                    if isinstance(message, dict):
                        content = message.get("content")
                        if isinstance(content, str) and content.strip():
                            LOGGER.info(
                                "WXO technician copilot invoked successfully with plain-text response: agent=%s record=%s",
                                agent_ref,
                                record.record_id,
                            )
                            return (
                                content.strip(),
                                "wxo",
                                "watsonx Orchestrate Technician Copilot",
                            )
            raise exc
        if isinstance(response, dict):
            if isinstance(response.get("content"), str) and response["content"].strip():
                LOGGER.info(
                    "WXO technician copilot invoked successfully: agent=%s record=%s",
                    agent_ref,
                    record.record_id,
                )
                return (
                    response["content"].strip(),
                    "wxo",
                    "watsonx Orchestrate Technician Copilot",
                )
            if isinstance(response.get("answer"), str) and response["answer"].strip():
                LOGGER.info(
                    "WXO technician copilot invoked successfully: agent=%s record=%s",
                    agent_ref,
                    record.record_id,
                )
                return (
                    response["answer"].strip(),
                    "wxo",
                    "watsonx Orchestrate Technician Copilot",
                )
            if isinstance(response.get("response"), str) and response["response"].strip():
                LOGGER.info(
                    "WXO technician copilot invoked successfully: agent=%s record=%s",
                    agent_ref,
                    record.record_id,
                )
                return (
                    response["response"].strip(),
                    "wxo",
                    "watsonx Orchestrate Technician Copilot",
                )
            if isinstance(response.get("choices"), list) and response["choices"]:
                first_choice = response["choices"][0]
                if isinstance(first_choice, dict):
                    message = first_choice.get("message")
                    if isinstance(message, dict):
                        content = message.get("content")
                        if isinstance(content, str) and content.strip():
                            LOGGER.info(
                                "WXO technician copilot invoked successfully: agent=%s record=%s",
                                agent_ref,
                                record.record_id,
                            )
                            return (
                                content.strip(),
                                "wxo",
                                "watsonx Orchestrate Technician Copilot",
                            )
        if isinstance(response, str) and response.strip():
            LOGGER.info(
                "WXO technician copilot invoked successfully: agent=%s record=%s",
                agent_ref,
                record.record_id,
            )
            return (
                response.strip(),
                "wxo",
                "watsonx Orchestrate Technician Copilot",
            )

        LOGGER.warning(
            "WXO technician copilot returned empty response: agent=%s record=%s; using fallback",
            agent_ref,
            record.record_id,
        )
        return (
            "The technician copilot returned an empty response.",
            "wxo",
            "watsonx Orchestrate Technician Copilot",
        )
    except Exception as exc:
        LOGGER.warning(
            "Technician Q&A fallback used after WXO failure: agent=%s record=%s error=%s",
            agent_ref,
            record.record_id,
            exc,
        )
        return (
            answer_question_with_local_fallback(record, question),
            "local-fallback",
            "Local fallback assistant",
        )
    finally:
        if original_agent_ref is None:
            os.environ.pop("WXO_AGENT_ID_OR_NAME", None)
        else:
            os.environ["WXO_AGENT_ID_OR_NAME"] = original_agent_ref

# Made with Bob