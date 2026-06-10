import os


APP_NAME = os.getenv("APP_NAME", "serverless-event-processing-platform")
EVENT_BUS_NAME = os.getenv("EVENT_BUS_NAME", "internship-event-bus")
EVENT_TABLE_NAME = os.getenv("EVENT_TABLE_NAME", "event-audit-store")
IDEMPOTENCY_TABLE_NAME = os.getenv("IDEMPOTENCY_TABLE_NAME", "event-idempotency-store")
DLQ_URL = os.getenv("DLQ_URL", "")
AWS_REGION = os.getenv("AWS_REGION", "us-east-1")

