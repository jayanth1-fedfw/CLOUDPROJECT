from typing import Any

from shared.processor import process_sqs_records


PROCESSOR_NAME = "notification-processor"


def handler(event: dict[str, Any], _context: Any) -> dict[str, Any]:
    return process_sqs_records(event, PROCESSOR_NAME, process_notification)


def process_notification(event: dict[str, Any]) -> str:
    payload = event["payload"]
    channel = payload.get("channel")
    recipient = payload.get("recipient")
    if not channel or not recipient:
        raise ValueError("channel and recipient are required.")
    return f"Notification queued for {recipient} through {channel}."

