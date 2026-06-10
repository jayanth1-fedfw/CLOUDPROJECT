import json
from typing import Any, Callable


Handler = Callable[[dict[str, Any]], str]


def process_sqs_records(lambda_event: dict[str, Any], processor_name: str, handler: Handler) -> dict[str, Any]:
    from shared.event_store import record_event
    from shared.idempotency import claim_event

    processed = 0
    skipped = 0
    failed = 0

    for record in lambda_event.get("Records", []):
        body = json.loads(record.get("body", "{}"))
        event = body.get("detail") or body
        event_id = event["eventId"]

        if not claim_event(event_id, processor_name):
            skipped += 1
            continue

        try:
            message = handler(event)
            record_event(event, "PROCESSED", processor_name, message)
            processed += 1
        except Exception as error:
            failed += 1
            record_event(event, "FAILED", processor_name, str(error))
            raise

    return {"processed": processed, "skipped": skipped, "failed": failed}
