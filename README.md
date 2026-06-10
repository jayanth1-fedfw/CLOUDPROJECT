# Serverless Event Processing Platform

Industry-grade capstone project for internship students. This project demonstrates a production-style event-driven architecture using AWS Serverless services: API Gateway, Lambda, EventBridge, SQS, DynamoDB, DLQ handling, idempotency, audit logs, and local simulation.

## Problem Statement

Modern cloud applications process thousands of asynchronous events: orders, payments, inventory alerts, and notifications. This platform accepts business events through an API, routes them by event type, processes them asynchronously, stores audit results, prevents duplicate processing, and supports dead-letter replay.

## Architecture

```mermaid
flowchart LR
  Client["Client / Producer"] --> API["API Gateway"]
  API --> Ingest["Ingest Lambda"]
  Ingest --> Bus["EventBridge Event Bus"]
  Bus --> OrderQ["Order SQS Queue"]
  Bus --> PaymentQ["Payment SQS Queue"]
  Bus --> InventoryQ["Inventory SQS Queue"]
  Bus --> NotifyQ["Notification SQS Queue"]
  OrderQ --> OrderFn["Order Processor Lambda"]
  PaymentQ --> PaymentFn["Payment Processor Lambda"]
  InventoryQ --> InventoryFn["Inventory Processor Lambda"]
  NotifyQ --> NotifyFn["Notification Processor Lambda"]
  OrderFn --> Audit["DynamoDB Audit Table"]
  PaymentFn --> Audit
  InventoryFn --> Audit
  NotifyFn --> Audit
  OrderQ --> DLQ["Dead Letter Queue"]
  PaymentQ --> DLQ
  InventoryQ --> DLQ
  NotifyQ --> DLQ
```

## Features

- API-based event ingestion with validation.
- EventBridge rules for event-type routing.
- SQS buffering for backpressure and retry safety.
- Lambda processors for orders, payments, inventory, and notifications.
- DynamoDB audit table for processing history.
- Idempotency table to avoid duplicate event processing.
- Dead-letter queue and replay endpoint.
- Local simulator and unit tests for offline development.

## Folder Structure

```text
.
├── template.yaml                 # AWS SAM infrastructure
├── local_simulator.py            # Offline event flow demo
├── events/                       # Sample event payloads
├── src/
│   ├── ingest/                   # API ingestion Lambda
│   ├── processors/               # Business event processors
│   ├── audit_api/                # Audit query Lambda
│   ├── dlq_replayer/             # Replay Lambda
│   └── shared/                   # Models, AWS clients, idempotency, store
├── tests/                        # Unit tests
└── docs/                         # Architecture, deployment, runbook
```

## Run Locally

```powershell
python local_simulator.py events/order.created.json
python -m unittest discover tests
```

## Deploy With AWS SAM

Prerequisites:

- AWS CLI configured with an IAM user/role.
- AWS SAM CLI installed.
- Python 3.12.

```powershell
sam build
sam deploy --guided
```

After deployment, send an event:

```powershell
curl -X POST https://YOUR_API_ID.execute-api.YOUR_REGION.amazonaws.com/prod/events `
  -H "Content-Type: application/json" `
  -d @events/order.created.json
```

## Supported Event Types

- `order.created`
- `payment.completed`
- `inventory.low`
- `notification.requested`

## Internship Learning Outcomes

- Design event-driven cloud systems.
- Understand serverless deployment and IAM permissions.
- Implement reliable async processing with queues and DLQs.
- Apply idempotency and audit logging.
- Write testable Lambda code.
- Document production runbooks and deployment steps.

