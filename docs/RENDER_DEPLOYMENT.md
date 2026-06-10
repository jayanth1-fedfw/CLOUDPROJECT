# Render Deployment

This repository includes a Render Blueprint file named `render.yaml`.

## Option 1: Deploy From Blueprint

1. Push this repo to GitHub.
2. Open Render Dashboard.
3. Select **New +** → **Blueprint**.
4. Connect `jayanth1-fedfw/CLOUDPROJECT`.
5. Render reads `render.yaml` and creates the web service.

## Option 2: Manual Web Service

Create a new Render Web Service with:

- Runtime: `Python`
- Build command: `pip install -r requirements.txt`
- Start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
- Health check path: `/health`

If Render shows `Running 'npm run start'`, the service was created as a Node service or kept an old Node start command. Fix the service settings:

1. Open the Render service.
2. Go to **Settings**.
3. Set **Runtime** to `Python`.
4. Set **Build Command** to `pip install -r requirements.txt`.
5. Set **Start Command** to `uvicorn main:app --host 0.0.0.0 --port $PORT`.
6. Save and click **Manual Deploy**.

This repo also includes a root `package.json` fallback so accidental `npm run start` delegates to the Python backend, but the recommended Render runtime is still `Python`.

## Test After Deploy

```powershell
curl https://YOUR-RENDER-URL.onrender.com/health
curl https://YOUR-RENDER-URL.onrender.com/
```

Send an event:

```powershell
curl -X POST https://YOUR-RENDER-URL.onrender.com/events `
  -H "Content-Type: application/json" `
  -d @events/order.created.json
```

Query results:

```powershell
curl https://YOUR-RENDER-URL.onrender.com/events
curl https://YOUR-RENDER-URL.onrender.com/metrics
curl https://YOUR-RENDER-URL.onrender.com/dlq
```

## Frontend Static Site

The Blueprint also creates a static dashboard service named `event-platform-dashboard`.

Frontend settings:

- Runtime: `Static`
- Root directory: `frontend`
- Build command: `npm install && npm run build`
- Publish directory: `dist`
- Environment variable: `VITE_API_BASE_URL=https://serverless-event-processing-platform.onrender.com`

If Render gives your backend a different public URL, update `VITE_API_BASE_URL` in the frontend service settings and redeploy the static site.

If a static deploy logs `serverless-event-processing-platform@1.0.0 postinstall`, Render is installing dependencies from the repo root. Set **Root Directory** to `frontend` or sync the latest `render.yaml`.

## Important Note

The Render runtime uses SQLite in `/tmp/event-platform` for a lightweight demo deployment. This is excellent for internship demonstration. For production, use Render PostgreSQL or AWS DynamoDB.
