from __future__ import annotations

from typing import Any, Dict

from shared.models import IssueRecord, utc_now_iso


def map_urgency_to_priority(urgency_level: str) -> str:
    mapping = {
        "CRITICAL": "1-Critical",
        "HIGH": "2-High",
        "MEDIUM": "3-Medium",
        "LOW": "4-Low",
    }
    return mapping.get(urgency_level.upper(), "3-Medium")


def build_record_id(sequence_number: int) -> str:
    return f"PM-{sequence_number:05d}"


def build_issue_record(
    agent_response: Dict[str, Any],
    record_id: str,
    deep_link_url: str,
    source_topic: str = "fab.maintenance.agent.responses",
) -> IssueRecord:
    now = utc_now_iso()
    decision = agent_response.get("agentDecision", {}) or {}
    analysis = agent_response.get("maintenanceAnalysis", {}) or {}

    return IssueRecord(
        record_id=record_id,
        status="NEW",
        priority=map_urgency_to_priority(str(decision.get("urgencyLevel", "MEDIUM"))),
        created_at=now,
        updated_at=now,
        source_alert_id=str(agent_response.get("alertId", "")),
        tool_id=str(agent_response.get("toolId", "")),
        chamber_id=str(agent_response.get("chamberId", "")),
        subsystem_id=str(agent_response.get("subsystemId", "")),
        anomaly_type=str(agent_response.get("anomalyType", "")),
        severity=str(agent_response.get("severity", "")),
        urgency_level=str(decision.get("urgencyLevel", "MEDIUM")),
        urgency_score=int(decision.get("urgencyScore", 0)),
        likely_cause=str(decision.get("likelyCause", "")),
        downtime_recommendation=str(decision.get("downtimeRecommendation", "")),
        escalation_required=bool(decision.get("escalationRequired", False)),
        failure_mode=str(analysis.get("likelyFailureMode", "")),
        operational_risk=str(analysis.get("operationalRisk", "")),
        technician_summary=str(agent_response.get("technicianSummary", "")),
        explanation=str(agent_response.get("explanation", "")),
        recommended_actions=list(decision.get("recommendedActions", [])),
        source_topic=source_topic,
        notification_status="PENDING",
        sms_message="",
        deep_link_url=deep_link_url,
    )

# Made with Bob
