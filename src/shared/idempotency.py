from botocore.exceptions import ClientError

from shared.aws_clients import resource
from shared.config import IDEMPOTENCY_TABLE_NAME
from shared.models import now_iso


def claim_event(event_id: str, processor: str) -> bool:
    table = resource("dynamodb").Table(IDEMPOTENCY_TABLE_NAME)
    try:
        table.put_item(
            Item={
                "idempotencyKey": f"{processor}#{event_id}",
                "eventId": event_id,
                "processor": processor,
                "createdAt": now_iso(),
            },
            ConditionExpression="attribute_not_exists(idempotencyKey)",
        )
        return True
    except ClientError as error:
        if error.response.get("Error", {}).get("Code") == "ConditionalCheckFailedException":
            return False
        raise

