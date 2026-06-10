from pathlib import Path
import sys
from typing import Any

from fastapi import BackgroundTasks, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from processors.inventory_processor import process_inventory
from processors.notification_processor import process_notification
from processors.order_processor import process_order
from processors.payment_processor import process_payment
from runtime.store import EventStore
from shared.models import PlatformEvent, VALID_EVENT_TYPES


app = FastAPI(
    title="Serverless Event Processing Platform",
    description="Industry-grade event ingestion, routing, audit, idempotency, and DLQ backend.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

store = EventStore()

PROCESSORS = {
    "order.created": ("order-processor", process_order),
    "payment.completed": ("payment-processor", process_payment),
    "inventory.low": ("inventory-processor", process_inventory),
    "notification.requested": ("notification-processor", process_notification),
}


class EventRequest(BaseModel):
    eventType: str = Field(..., examples=["order.created"])
    source: str = Field(default="api")
    tenantId: str = Field(default="default")
    payload: dict[str, Any]
    eventId: str | None = None
    correlationId: str | None = None
    schemaVersion: str = "1.0"


class ReplayRequest(BaseModel):
    eventId: str


@app.get("/")
def root() -> dict[str, Any]:
    return {
        "name": "Serverless Event Processing Platform",
        "status": "running",
        "docs": "/docs",
        "health": "/health",
        "supportedEventTypes": sorted(VALID_EVENT_TYPES),
    }


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/events", status_code=202)
def ingest_event(request: EventRequest, background_tasks: BackgroundTasks) -> dict[str, Any]:
    try:
        platform_event = PlatformEvent.from_dict(request.model_dump(exclude_none=True))
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

    event = platform_event.to_dict()
    store.record_event(event, "RECEIVED", "api", "Event accepted and queued for processing.")
    background_tasks.add_task(process_event, event)

    return {
        "message": "Event accepted.",
        "eventId": event["eventId"],
        "eventType": event["eventType"],
        "correlationId": event["correlationId"],
        "status": "RECEIVED",
    }


@app.get("/events")
def list_events(
    limit: int = Query(default=50, ge=1, le=200),
    status: str | None = Query(default=None),
) -> dict[str, Any]:
    events = store.list_events(limit=limit, status=status)
    return {"count": len(events), "events": events}


@app.get("/events/{event_id}")
def get_event(event_id: str) -> dict[str, Any]:
    event = store.get_event(event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found.")
    return event


@app.get("/metrics")
def metrics() -> dict[str, Any]:
    return store.metrics()


@app.get("/dlq")
def list_dlq(limit: int = Query(default=50, ge=1, le=200)) -> dict[str, Any]:
    events = store.list_dlq_events(limit)
    return {"count": len(events), "events": events}


@app.post("/events/replay", status_code=202)
def replay_event(request: ReplayRequest, background_tasks: BackgroundTasks) -> dict[str, Any]:
    event_record = store.get_event(request.eventId)
    if not event_record:
        raise HTTPException(status_code=404, detail="Event not found.")

    event = {
        "eventId": event_record["eventId"],
        "eventType": event_record["eventType"],
        "tenantId": event_record["tenantId"],
        "correlationId": event_record["correlationId"],
        "payload": event_record["payload"],
        "createdAt": event_record["createdAt"],
        "source": "replay-api",
        "schemaVersion": "1.0",
    }
    store.record_event(event, "REPLAY_QUEUED", "replay-api", "Replay queued.")
    background_tasks.add_task(process_event, event, True)
    return {"message": "Replay queued.", "eventId": request.eventId}


def process_event(event: dict[str, Any], force: bool = False) -> None:
    processor_name, handler = PROCESSORS[event["eventType"]]

    if not force and not store.claim_event(event["eventId"], processor_name):
        store.record_event(event, "SKIPPED", processor_name, "Duplicate event skipped by idempotency guard.")
        return

    try:
        message = handler(event)
        store.record_event(event, "PROCESSED", processor_name, message)
    except Exception as error:
        reason = str(error)
        store.record_event(event, "FAILED", processor_name, reason)
        store.add_dlq_event(event, reason)

