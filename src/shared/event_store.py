from decimal import Decimal
import json
from typing import Any

from shared.aws_clients import resource
from shared.config import EVENT_TABLE_NAME
from shared.models import now_iso


def record_event(event: dict[str, Any], status: str, processor: str, message: str = "") -> None:
    table = resource("dynamodb").Table(EVENT_TABLE_NAME)
    table.put_item(
        Item={
            "eventId": event["eventId"],
            "createdAt": event.get("createdAt", now_iso()),
            "eventType": event["eventType"],
            "tenantId": event.get("tenantId", "default"),
            "correlationId": event.get("correlationId", ""),
            "processor": processor,
            "status": status,
            "message": message,
            "payload": _to_dynamodb_value(event.get("payload", {})),
            "updatedAt": now_iso(),
        }
    )


def list_events(limit: int = 25) -> list[dict[str, Any]]:
    table = resource("dynamodb").Table(EVENT_TABLE_NAME)
    response = table.scan(Limit=limit)
    return response.get("Items", [])


def _to_dynamodb_value(value: Any) -> Any:
    return json.loads(json.dumps(value), parse_float=Decimal)

