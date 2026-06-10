from typing import Any

from shared.processor import process_sqs_records


PROCESSOR_NAME = "order-processor"


def handler(event: dict[str, Any], _context: Any) -> dict[str, Any]:
    return process_sqs_records(event, PROCESSOR_NAME, process_order)


def process_order(event: dict[str, Any]) -> str:
    payload = event["payload"]
    order_id = payload.get("orderId")
    amount = payload.get("amount")
    if not order_id:
        raise ValueError("orderId is required.")
    return f"Order {order_id} accepted for amount {amount}."

