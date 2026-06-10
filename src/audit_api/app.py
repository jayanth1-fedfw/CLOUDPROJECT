from typing import Any

from shared.event_store import list_events
from shared.response import json_response


def handler(api_event: dict[str, Any], _context: Any) -> dict[str, Any]:
    query = api_event.get("queryStringParameters") or {}
    limit = int(query.get("limit", 25))
    limit = max(1, min(limit, 100))
    return json_response(200, {"events": list_events(limit), "count": limit})

