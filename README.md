# Serverless Event Processing Platform

Industry-grade capstone project for internship students. This project demonstrates a production-style event-driven architecture using AWS Serverless services and also includes a Render-ready FastAPI backend for live demos.

## Problem Statement

Modern cloud applications process thousands of asynchronous events: orders, payments, inventory alerts, and notifications. This platform accepts business events through an API, routes them by event type, processes them asynchronously, stores audit results, prevents duplicate processing, and supports dead-letter replay.

## Architecture

```mermaid
flowchart LR
  Client["Client / Producer"] --> API["API Gateway / FastAPI"]
  API --> Ingest["Ingest Handler"]
  Ingest --> Bus["Event Router"]
  Bus --> OrderQ["Order Queue"]
  Bus --> PaymentQ["Payment Queue"]
  Bus --> InventoryQ["Inventory Queue"]
  Bus --> NotifyQ["Notification Queue"]
  OrderQ --> OrderFn["Order Processor"]
  PaymentQ --> PaymentFn["Payment Processor"]
  InventoryQ --> InventoryFn["Inventory Processor"]
  NotifyQ --> NotifyFn["Notification Processor"]
  OrderFn --> Audit["Audit Store"]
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
- EventBridge rules for AWS event-type routing.
- Render-deployable FastAPI backend for live demos.
- SQLite audit store for Render demo deployment.
- SQS buffering and DLQ pattern in AWS SAM template.
- Processor modules for orders, payments, inventory, and notifications.
- Idempotency guard to avoid duplicate event processing.
- Audit logs, metrics, dead-letter inspection, and replay endpoint.
- Local simulator and unit tests for offline development.

## Folder Structure

```text
.
├── main.py                       # Render-ready FastAPI backend
├── render.yaml                   # Render Blueprint
├── template.yaml                 # AWS SAM infrastructure
├── local_simulator.py            # Offline event flow demo
├── events/                       # Sample event payloads
├── src/
│   ├── ingest/                   # API ingestion Lambda
│   ├── processors/               # Business event processors
│   ├── audit_api/                # Audit query Lambda
│   ├── dlq_replayer/             # Replay Lambda
│   ├── runtime/                  # Render runtime persistence
│   └── shared/                   # Models, AWS clients, idempotency, store
├── tests/                        # Unit tests
└── docs/                         # Architecture, deployment, runbook
```

## Run Locally

```powershell
python local_simulator.py events/order.created.json
python -m unittest discover tests
```

Run the Render-ready backend locally:

```powershell
pip install -r requirements.txt
uvicorn main:app --reload
```

Open:

- `http://127.0.0.1:8000/docs`
- `http://127.0.0.1:8000/health`

## Deploy On Render

This project includes `render.yaml`. Render's FastAPI deployment uses:

- Build command: `pip install -r requirements.txt`
- Start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
- Health check path: `/health`

See `docs/RENDER_DEPLOYMENT.md` for complete Render steps.

If Render logs show `npm run start`, change the service Runtime to `Python` and use the commands above. A root `package.json` fallback is included, but Python runtime is the correct deployment mode.

## Render API Endpoints

- `GET /health`
- `POST /events`
- `GET /events`
- `GET /events/{event_id}`
- `GET /metrics`
- `GET /dlq`
- `POST /events/replay`

## Frontend Dashboard

The `frontend/` folder contains a React + Vite dashboard for:

- Submitting sample events.
- Viewing audit history.
- Checking metrics.
- Inspecting and replaying DLQ events.

Deploy it on Render as a Static Site:

- Root directory: `frontend`
- Build command: `npm install && npm run build`
- Publish directory: `dist`
- Environment variable: `VITE_API_BASE_URL=https://serverless-event-processing-platform.onrender.com`

If your backend Render URL is different, update `VITE_API_BASE_URL` before deploying the frontend.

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
- Write testable backend code.
- Deploy a backend on Render using a production-style start command.
- Document production runbooks and deployment steps.
