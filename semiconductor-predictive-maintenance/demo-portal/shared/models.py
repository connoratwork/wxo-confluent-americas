from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


@dataclass
class TechnicianChatMessage:
    message_id: str
    record_id: str
    role: str
    content: str
    created_at: str
    response_source: str = ""
    response_label: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "message_id": self.message_id,
            "record_id": self.record_id,
            "role": self.role,
            "content": self.content,
            "created_at": self.created_at,
            "response_source": self.response_source,
            "response_label": self.response_label,
        }

    @classmethod
    def from_dict(cls, payload: Dict[str, Any]) -> "TechnicianChatMessage":
        return cls(
            message_id=str(payload["message_id"]),
            record_id=str(payload["record_id"]),
            role=str(payload["role"]),
            content=str(payload["content"]),
            created_at=str(payload["created_at"]),
            response_source=str(payload.get("response_source", "")),
            response_label=str(payload.get("response_label", "")),
        )


@dataclass
class IssueRecord:
    record_id: str
    status: str
    priority: str
    created_at: str
    updated_at: str
    source_alert_id: str
    tool_id: str
    chamber_id: str
    subsystem_id: str
    anomaly_type: str
    severity: str
    urgency_level: str
    urgency_score: int
    likely_cause: str
    downtime_recommendation: str
    escalation_required: bool
    failure_mode: str
    operational_risk: str
    technician_summary: str
    explanation: str
    recommended_actions: List[str] = field(default_factory=list)
    source_topic: str = "fab.maintenance.agent.responses"
    assigned_to: str = "Unassigned"
    site_id: str = "FAB-01"
    line_id: str = "ETCH-LINE-1"
    work_order_type: str = "Predictive Maintenance"
    asset_class: str = "Semiconductor Tool"
    notification_status: str = "PENDING"
    sms_message: str = ""
    deep_link_url: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "record_id": self.record_id,
            "status": self.status,
            "priority": self.priority,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "source_alert_id": self.source_alert_id,
            "tool_id": self.tool_id,
            "chamber_id": self.chamber_id,
            "subsystem_id": self.subsystem_id,
            "anomaly_type": self.anomaly_type,
            "severity": self.severity,
            "urgency_level": self.urgency_level,
            "urgency_score": self.urgency_score,
            "likely_cause": self.likely_cause,
            "downtime_recommendation": self.downtime_recommendation,
            "escalation_required": self.escalation_required,
            "failure_mode": self.failure_mode,
            "operational_risk": self.operational_risk,
            "technician_summary": self.technician_summary,
            "explanation": self.explanation,
            "recommended_actions": self.recommended_actions,
            "source_topic": self.source_topic,
            "assigned_to": self.assigned_to,
            "site_id": self.site_id,
            "line_id": self.line_id,
            "work_order_type": self.work_order_type,
            "asset_class": self.asset_class,
            "notification_status": self.notification_status,
            "sms_message": self.sms_message,
            "deep_link_url": self.deep_link_url,
        }

    @classmethod
    def from_dict(cls, payload: Dict[str, Any]) -> "IssueRecord":
        return cls(
            record_id=str(payload["record_id"]),
            status=str(payload["status"]),
            priority=str(payload["priority"]),
            created_at=str(payload["created_at"]),
            updated_at=str(payload["updated_at"]),
            source_alert_id=str(payload["source_alert_id"]),
            tool_id=str(payload["tool_id"]),
            chamber_id=str(payload["chamber_id"]),
            subsystem_id=str(payload["subsystem_id"]),
            anomaly_type=str(payload["anomaly_type"]),
            severity=str(payload["severity"]),
            urgency_level=str(payload["urgency_level"]),
            urgency_score=int(payload["urgency_score"]),
            likely_cause=str(payload["likely_cause"]),
            downtime_recommendation=str(payload["downtime_recommendation"]),
            escalation_required=bool(payload["escalation_required"]),
            failure_mode=str(payload["failure_mode"]),
            operational_risk=str(payload["operational_risk"]),
            technician_summary=str(payload["technician_summary"]),
            explanation=str(payload["explanation"]),
            recommended_actions=list(payload.get("recommended_actions", [])),
            source_topic=str(payload.get("source_topic", "fab.maintenance.agent.responses")),
            assigned_to=str(payload.get("assigned_to", "Unassigned")),
            site_id=str(payload.get("site_id", "FAB-01")),
            line_id=str(payload.get("line_id", "ETCH-LINE-1")),
            work_order_type=str(payload.get("work_order_type", "Predictive Maintenance")),
            asset_class=str(payload.get("asset_class", "Semiconductor Tool")),
            notification_status=str(payload.get("notification_status", "PENDING")),
            sms_message=str(payload.get("sms_message", "")),
            deep_link_url=str(payload.get("deep_link_url", "")),
        )

# Made with Bob
