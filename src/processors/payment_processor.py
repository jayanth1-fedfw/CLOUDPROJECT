from typing import Any

from shared.processor import process_sqs_records


PROCESSOR_NAME = "payment-processor"


def handler(event: dict[str, Any], _context: Any) -> dict[str, Any]:
    return process_sqs_records(event, PROCESSOR_NAME, process_payment)


def process_payment(event: dict[str, Any]) -> str:
    payload = event["payload"]
    payment_id = payload.get("paymentId")
    status = payload.get("status")
    if not payment_id:
        raise ValueError("paymentId is required.")
    return f"Payment {payment_id} completed with status {status}."

