# Operations Runbook

## Event Not Processing

1. Check CloudWatch logs for the processor Lambda.
2. Check the SQS queue visible message count.
3. Check the dead-letter queue.
4. Query the DynamoDB audit table for the `eventId`.

## Duplicate Events

Expected behavior: duplicates are skipped by the idempotency table using:

```text
processorName#eventId
```

## Replaying Failed Events

1. Inspect DLQ message payload.
2. Fix the payload or processor bug.
3. POST the event to `/events/replay`.

## Scaling Notes

- Increase Lambda memory for CPU-heavy handlers.
- Tune SQS `BatchSize`.
- Add reserved concurrency to protect downstream systems.
- Add EventBridge archive/replay for advanced recovery.

