from typing import Any

from shared.processor import process_sqs_records


PROCESSOR_NAME = "inventory-processor"


def handler(event: dict[str, Any], _context: Any) -> dict[str, Any]:
    return process_sqs_records(event, PROCESSOR_NAME, process_inventory)


def process_inventory(event: dict[str, Any]) -> str:
    payload = event["payload"]
    sku = payload.get("sku")
    remaining = payload.get("remaining")
    if not sku:
        raise ValueError("sku is required.")
    return f"Inventory alert raised for SKU {sku}; remaining quantity is {remaining}."

