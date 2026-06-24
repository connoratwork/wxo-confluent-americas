from __future__ import annotations

from .db import initialize_database, upsert_issue_record
from .models import IssueRecord, utc_now_iso


def seed_sample_issue() -> None:
    initialize_database()
    now = utc_now_iso()
    record = IssueRecord(
        record_id="PM-10001",
        status="NEW",
        priority="1-Critical",
        created_at=now,
        updated_at=now,
        source_alert_id="ALERT-DEMO-001",
        tool_id="ETCH-TOOL-07",
        chamber_id="C2",
        subsystem_id="VACUUM_PUMP",
        anomaly_type="VIBRATION_SPIKE",
        severity="CRITICAL",
        urgency_level="CRITICAL",
        urgency_score=9,
        likely_cause="Early mechanical degradation of vacuum pump bearings",
        downtime_recommendation="IMMEDIATE_INTERVENTION",
        escalation_required=True,
        failure_mode="Bearing wear or mechanical imbalance in vacuum pump",
        operational_risk="Potential throughput loss, wafer quality impact, and unscheduled downtime",
        technician_summary="Vibration exceeds baseline by more than 50%. Immediate inspection, load reduction, and work order creation are required.",
        explanation="Deviation exceeds critical threshold and estimated time to failure is low. Immediate intervention is recommended to avoid unscheduled downtime.",
        recommended_actions=[
            "INSPECT_IMMEDIATELY",
            "REDUCE_LOAD",
            "ESCALATE_TO_REMOTE_ENGINEERING",
            "CREATE_WORK_ORDER",
        ],
        notification_status="SIMULATED_SENT",
        sms_message="Critical anomaly detected on ETCH-TOOL-07. Record PM-10001 created. Review: http://localhost:5001/issues/PM-10001",
        deep_link_url="http://localhost:5001/issues/PM-10001",
    )
    upsert_issue_record(record)


if __name__ == "__main__":
    seed_sample_issue()
    print("Seeded sample issue record PM-10001")

# Made with Bob
