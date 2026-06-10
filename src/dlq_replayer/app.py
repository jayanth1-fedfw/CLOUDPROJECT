import json
from typing import Any

from shared.aws_clients import client
from shared.config import EVENT_BUS_NAME
from shared.models import PlatformEvent
from shared.response import json_response


def handler(api_event: dict[str, Any], _context: Any) -> dict[str, Any]:
    try:
        body = json.loads(api_event.get("body") or "{}")
        event = PlatformEvent.from_dict(body)
    except (json.JSONDecodeError, ValueError) as error:
        return json_response(400, {"error": str(error)})

    response = client("events").put_events(Entries=[event.to_eventbridge_entry(EVENT_BUS_NAME)])
    return json_response(202, {"message": "Event replay submitted.", "eventId": event.event_id, "details": response})

