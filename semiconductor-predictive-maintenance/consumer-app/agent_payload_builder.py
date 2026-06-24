#!/usr/bin/env python3
"""
Helpers to convert maintenance anomaly alerts into watsonx Orchestrate agent requests.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict


def epoch_millis_to_iso8601(value: Any) -> str:
    """
    Convert epoch milliseconds or passthrough ISO timestamps into ISO 8601 UTC format.
    """
    if value is None or value == "":
        return ""

    if isinstance(value, str):
        return value

    if isinstance(value, (int, float)):
        dt = datetime.fromtimestamp(float(value) / 1000.0, tz=timezone.utc)
        return dt.isoformat().replace("+00:00", "Z")

    return str(value)


def coalesce(*values: Any) -> Any:
    for value in values:
        if value is not None and value != "":
            return value
    return None


def string_or_empty(*values: Any) -> str:
    value = coalesce(*values)
    return "" if value is None else str(value)


def number_or_zero(*values: Any) -> float:
    value = coalesce(*values)
    if value is None:
        return 0.0
    return float(value)


def int_or_zero(*values: Any) -> int:
    value = coalesce(*values)
    if value is None:
        return 0
    return int(value)


def build_equipment_details(alert: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "equipmentType": string_or_empty(alert.get("equipmentType")),
        "fabId": string_or_empty(alert.get("fabId")),
        "customerSiteId": string_or_empty(alert.get("customerSiteId")),
        "lineId": string_or_empty(alert.get("lineId")),
        "metricName": string_or_empty(alert.get("metricName")),
        "metricUnit": string_or_empty(alert.get("metricUnit")),
    }


def build_anomaly_analysis(alert: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "baselineValue": number_or_zero(alert.get("baselineValue")),
        "currentValue": number_or_zero(alert.get("currentValue")),
        "deviationPercent": number_or_zero(alert.get("deviationPercent")),
        "driftRate": number_or_zero(alert.get("driftRate")),
        "anomalyTrend": "DEGRADING",
        "triggerType": string_or_empty(alert.get("anomalyType"), "PROCESS_DEGRADATION"),
    }


def build_failure_risk_analysis(alert: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "anomalyScore": number_or_zero(alert.get("anomalyScore")),
        "estimatedTimeToFailureHours": number_or_zero(alert.get("estimatedTimeToFailureHours")),
        "likelyImpact": string_or_empty(alert.get("likelyImpact")),
        "riskCategory": string_or_empty(alert.get("severity")),
        "historyNote": None,
    }


def build_agent_request(alert: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "alertId": string_or_empty(alert.get("alertId")),
        "anomalyType": string_or_empty(alert.get("anomalyType"), "PROCESS_DEGRADATION"),
        "severity": string_or_empty(alert.get("severity"), "HIGH"),
        "timestamp": epoch_millis_to_iso8601(coalesce(alert.get("timestamp"), alert.get("eventTime"))),
        "toolId": string_or_empty(alert.get("toolId")),
        "chamberId": string_or_empty(alert.get("chamberId")),
        "subsystemId": string_or_empty(alert.get("subsystemId")),
        "equipmentDetails": build_equipment_details(alert),
        "anomalyAnalysis": build_anomaly_analysis(alert),
        "failureRiskAnalysis": build_failure_risk_analysis(alert),
        "recommendation": string_or_empty(alert.get("recommendation")),
    }

# Made with Bob
