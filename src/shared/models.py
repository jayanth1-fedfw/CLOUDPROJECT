from dataclasses import dataclass
from datetime import datetime, timezone
import json
import uuid
from typing import Any


VALID_EVENT_TYPES = {
    "order.created",
    "payment.completed",
    "inventory.low",
    "notification.requested",
}


@dataclass(frozen=True)
class PlatformEvent:
    event_id: str
    event_type: str
    source: str
    tenant_id: str
    correlation_id: str
    payload: dict[str, Any]
    created_at: str
    schema_version: str = "1.0"

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "PlatformEvent":
        event_type = str(data.get("eventType") or data.get("event_type") or "").strip()
        source = str(data.get("source") or "api").strip()
        tenant_id = str(data.get("tenantId") or data.get("tenant_id") or "default").strip()
        payload = data.get("payload")

        if event_type not in VALID_EVENT_TYPES:
            raise ValueError(f"Unsupported eventType '{event_type}'.")
        if not isinstance(payload, dict):
            raise ValueError("payload must be a JSON object.")

        return cls(
            event_id=str(data.get("eventId") or data.get("event_id") or uuid.uuid4()),
            event_type=event_type,
            source=source,
            tenant_id=tenant_id,
            correlation_id=str(data.get("correlationId") or data.get("correlation_id") or uuid.uuid4()),
            payload=payload,
            created_at=str(data.get("createdAt") or now_iso()),
            schema_version=str(data.get("schemaVersion") or data.get("schema_version") or "1.0"),
        )

    def to_eventbridge_entry(self, bus_name: str) -> dict[str, Any]:
        return {
            "Source": self.source,
            "DetailType": self.event_type,
            "Detail": json.dumps(self.to_dict()),
            "EventBusName": bus_name,
        }

    def to_dict(self) -> dict[str, Any]:
        return {
            "eventId": self.event_id,
            "eventType": self.event_type,
            "source": self.source,
            "tenantId": self.tenant_id,
            "correlationId": self.correlation_id,
            "payload": self.payload,
            "createdAt": self.created_at,
            "schemaVersion": self.schema_version,
        }


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()

