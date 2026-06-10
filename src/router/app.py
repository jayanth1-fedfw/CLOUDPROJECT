import json
from typing import Any

from shared.models import now_iso


def handler(event: dict[str, Any], _context: Any) -> dict[str, Any]:
    detail = event.get("detail", {})
    if isinstance(detail, str):
        detail = json.loads(detail)

    routed_event = {
        **detail,
        "routedAt": now_iso(),
        "routeKey": detail.get("eventType", event.get("detail-type", "unknown")),
    }
    return routed_event

