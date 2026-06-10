import json
from typing import Any

from shared.aws_clients import client
from shared.config import EVENT_BUS_NAME
from shared.models import PlatformEvent
from shared.response import json_response


def handler(api_event: dict[str, Any], _context: Any) -> dict[str, Any]:
    if api_event.get("httpMethod") == "OPTIONS":
        return json_response(200, {"ok": True})

    try:
        body = json.loads(api_event.get("body") or "{}")
        platform_event = PlatformEvent.from_dict(body)
    except (json.JSONDecodeError, ValueError) as error:
        return json_response(400, {"error": str(error)})

    response = client("events").put_events(Entries=[platform_event.to_eventbridge_entry(EVENT_BUS_NAME)])
    failed_count = response.get("FailedEntryCount", 0)
    if failed_count:
        return json_response(502, {"error": "EventBridge rejected the event.", "details": response})

    return json_response(
        202,
        {
            "message": "Event accepted.",
            "eventId": platform_event.event_id,
            "eventType": platform_event.event_type,
            "correlationId": platform_event.correlation_id,
        },
    )

