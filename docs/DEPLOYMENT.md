# Deployment Guide

## 1. Configure AWS

```powershell
aws configure
aws sts get-caller-identity
```

## 2. Build

```powershell
sam build
```

## 3. Deploy

```powershell
sam deploy --guided
```

Suggested guided values:

- Stack name: `serverless-event-processing-platform`
- Region: your nearest AWS region
- Confirm changes before deploy: `Y`
- Allow SAM to create roles: `Y`

## 4. Test Ingestion

```powershell
curl -X POST <ApiUrl>/events `
  -H "Content-Type: application/json" `
  -d @events/order.created.json
```

## 5. View Audit Events

```powershell
curl <ApiUrl>/events?limit=10
```

## 6. Cleanup

```powershell
sam delete
```

