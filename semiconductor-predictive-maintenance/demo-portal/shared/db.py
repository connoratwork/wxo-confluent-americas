from __future__ import annotations

import json
import os
import sqlite3
from typing import Any, Dict, List, Optional

from .models import IssueRecord, TechnicianChatMessage


def get_database_path() -> str:
    return os.getenv("DATABASE_PATH", "./demo_portal.db")


def get_connection() -> sqlite3.Connection:
    connection = sqlite3.connect(get_database_path())
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database() -> None:
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS issue_records (
                record_id TEXT PRIMARY KEY,
                status TEXT NOT NULL,
                priority TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                source_alert_id TEXT NOT NULL,
                tool_id TEXT NOT NULL,
                chamber_id TEXT NOT NULL,
                subsystem_id TEXT NOT NULL,
                anomaly_type TEXT NOT NULL,
                severity TEXT NOT NULL,
                urgency_level TEXT NOT NULL,
                urgency_score INTEGER NOT NULL,
                likely_cause TEXT NOT NULL,
                downtime_recommendation TEXT NOT NULL,
                escalation_required INTEGER NOT NULL,
                failure_mode TEXT NOT NULL,
                operational_risk TEXT NOT NULL,
                technician_summary TEXT NOT NULL,
                explanation TEXT NOT NULL,
                recommended_actions TEXT NOT NULL,
                source_topic TEXT NOT NULL,
                assigned_to TEXT NOT NULL,
                site_id TEXT NOT NULL,
                line_id TEXT NOT NULL,
                work_order_type TEXT NOT NULL,
                asset_class TEXT NOT NULL,
                notification_status TEXT NOT NULL,
                sms_message TEXT NOT NULL,
                deep_link_url TEXT NOT NULL
            )
            """
        )
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS technician_chat_messages (
                message_id TEXT PRIMARY KEY,
                record_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TEXT NOT NULL,
                response_source TEXT NOT NULL DEFAULT '',
                response_label TEXT NOT NULL DEFAULT ''
            )
            """
        )
        existing_columns = {
            row["name"]
            for row in connection.execute("PRAGMA table_info(technician_chat_messages)").fetchall()
        }
        if "response_source" not in existing_columns:
            connection.execute(
                "ALTER TABLE technician_chat_messages ADD COLUMN response_source TEXT NOT NULL DEFAULT ''"
            )
        if "response_label" not in existing_columns:
            connection.execute(
                "ALTER TABLE technician_chat_messages ADD COLUMN response_label TEXT NOT NULL DEFAULT ''"
            )


def upsert_issue_record(record: IssueRecord) -> None:
    payload = record.to_dict()
    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO issue_records (
                record_id, status, priority, created_at, updated_at, source_alert_id,
                tool_id, chamber_id, subsystem_id, anomaly_type, severity,
                urgency_level, urgency_score, likely_cause, downtime_recommendation,
                escalation_required, failure_mode, operational_risk, technician_summary,
                explanation, recommended_actions, source_topic, assigned_to, site_id,
                line_id, work_order_type, asset_class, notification_status,
                sms_message, deep_link_url
            ) VALUES (
                :record_id, :status, :priority, :created_at, :updated_at, :source_alert_id,
                :tool_id, :chamber_id, :subsystem_id, :anomaly_type, :severity,
                :urgency_level, :urgency_score, :likely_cause, :downtime_recommendation,
                :escalation_required, :failure_mode, :operational_risk, :technician_summary,
                :explanation, :recommended_actions, :source_topic, :assigned_to, :site_id,
                :line_id, :work_order_type, :asset_class, :notification_status,
                :sms_message, :deep_link_url
            )
            ON CONFLICT(record_id) DO UPDATE SET
                status=excluded.status,
                priority=excluded.priority,
                updated_at=excluded.updated_at,
                likely_cause=excluded.likely_cause,
                downtime_recommendation=excluded.downtime_recommendation,
                escalation_required=excluded.escalation_required,
                failure_mode=excluded.failure_mode,
                operational_risk=excluded.operational_risk,
                technician_summary=excluded.technician_summary,
                explanation=excluded.explanation,
                recommended_actions=excluded.recommended_actions,
                notification_status=excluded.notification_status,
                sms_message=excluded.sms_message,
                deep_link_url=excluded.deep_link_url
            """,
            {
                **payload,
                "recommended_actions": json.dumps(payload["recommended_actions"]),
                "escalation_required": 1 if payload["escalation_required"] else 0,
            },
        )


def _row_to_issue_record(row: sqlite3.Row) -> IssueRecord:
    payload: Dict[str, Any] = dict(row)
    payload["recommended_actions"] = json.loads(payload["recommended_actions"])
    payload["escalation_required"] = bool(payload["escalation_required"])
    return IssueRecord.from_dict(payload)


def list_issue_records(limit: int = 100) -> List[IssueRecord]:
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT *
            FROM issue_records
            ORDER BY created_at DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
    return [_row_to_issue_record(row) for row in rows]


def list_sms_notifications(limit: int = 100) -> List[IssueRecord]:
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT *
            FROM issue_records
            WHERE sms_message <> ''
            ORDER BY created_at DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
    return [_row_to_issue_record(row) for row in rows]


def get_issue_record(record_id: str) -> Optional[IssueRecord]:
    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT *
            FROM issue_records
            WHERE record_id = ?
            """,
            (record_id,),
        ).fetchone()
    if row is None:
        return None
    return _row_to_issue_record(row)


def add_chat_message(message: TechnicianChatMessage) -> None:
    payload = message.to_dict()
    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO technician_chat_messages (
                message_id, record_id, role, content, created_at, response_source, response_label
            ) VALUES (
                :message_id, :record_id, :role, :content, :created_at, :response_source, :response_label
            )
            """,
            payload,
        )


def list_chat_messages(record_id: str) -> List[TechnicianChatMessage]:
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT *
            FROM technician_chat_messages
            WHERE record_id = ?
            ORDER BY created_at ASC
            """,
            (record_id,),
        ).fetchall()
    return [TechnicianChatMessage.from_dict(dict(row)) for row in rows]

# Made with Bob
