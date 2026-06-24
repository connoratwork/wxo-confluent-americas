from __future__ import annotations

import json
import logging
import os
import uuid
from urllib.parse import quote

from dotenv import load_dotenv
from flask import Flask, abort, jsonify, redirect, render_template, request, url_for

from shared.db import (
    add_chat_message,
    get_issue_record,
    initialize_database,
    list_chat_messages,
    list_issue_records,
    list_sms_notifications,
)
from shared.models import TechnicianChatMessage, utc_now_iso
from webapp.technician_assistant import answer_question, build_issue_context

load_dotenv(override=True)

logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO").upper(),
    format="%(asctime)s %(levelname)s %(name)s - %(message)s",
)

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "demo-portal-secret")


def build_wxo_chat_link(record, chat_messages) -> str:
    base_url = os.getenv("WXO_UI_AGENT_URL", "").strip()
    if not base_url:
        return ""

    agent_ref = os.getenv("WXO_TECHNICIAN_AGENT_ID_OR_NAME", "").strip()
    transcript = [
        {"role": message.role, "content": message.content, "created_at": message.created_at}
        for message in chat_messages
    ]
    context_payload = {
        "agent": agent_ref,
        "recordId": record.record_id,
        "issueContext": build_issue_context(record),
        "chatHistory": transcript,
    }
    return f"{base_url}?context={quote(json.dumps(context_payload))}"


@app.route("/")
def dashboard():
    records = list_issue_records(limit=100)
    return render_template("dashboard.html", records=records)


@app.route("/sms")
def sms_inbox():
    notifications = list_sms_notifications(limit=100)
    return render_template("sms_inbox.html", notifications=notifications, phone_only=False)


@app.route("/api/sms-notifications")
def sms_notifications_api():
    notifications = list_sms_notifications(limit=100)
    return jsonify(
        {
            "notifications": [
                {
                    "record_id": record.record_id,
                    "subsystem_id": record.subsystem_id,
                    "priority": record.priority,
                    "urgency_level": record.urgency_level,
                    "issue_url": url_for("issue_detail", record_id=record.record_id),
                }
                for record in notifications
            ]
        }
    )


@app.route("/sms/phone")
def sms_phone_view():
    notifications = list_sms_notifications(limit=100)
    return render_template("sms_inbox.html", notifications=notifications, phone_only=True)


@app.route("/issues/<record_id>", methods=["GET", "POST"])
def issue_detail(record_id: str):
    record = get_issue_record(record_id)
    if record is None:
        abort(404)

    if request.method == "POST":
        question = request.form.get("question", "").strip()
        if question:
            technician_message = TechnicianChatMessage(
                message_id=str(uuid.uuid4()),
                record_id=record_id,
                role="technician",
                content=question,
                created_at=utc_now_iso(),
            )
            add_chat_message(technician_message)

            answer_text, response_source, response_label = answer_question(record, question)

            assistant_message = TechnicianChatMessage(
                message_id=str(uuid.uuid4()),
                record_id=record_id,
                role="assistant",
                content=answer_text,
                created_at=utc_now_iso(),
                response_source=response_source,
                response_label=response_label,
            )
            add_chat_message(assistant_message)

            if request.headers.get("X-Requested-With") == "XMLHttpRequest":
                return jsonify(
                    {
                        "technician_message": {
                            "role": technician_message.role,
                            "content": technician_message.content,
                            "created_at": technician_message.created_at,
                            "response_label": technician_message.response_label,
                        },
                        "assistant_message": {
                            "role": assistant_message.role,
                            "content": assistant_message.content,
                            "created_at": assistant_message.created_at,
                            "response_label": assistant_message.response_label,
                        },
                    }
                )

        return redirect(url_for("issue_detail", record_id=record_id))

    chat_messages = list_chat_messages(record_id)
    return render_template(
        "issue_detail.html",
        record=record,
        chat_messages=chat_messages,
        wxo_ui_agent_url=build_wxo_chat_link(record, chat_messages),
    )


def main() -> None:
    initialize_database()
    port = int(os.getenv("PORT", "5001"))
    app.run(host="0.0.0.0", port=port, debug=True)


if __name__ == "__main__":
    main()

# Made with Bob
