const API_BASE = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...(options.headers || {})
    },
    ...options
  });

  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(data.detail || data.error || `Request failed with ${response.status}`);
  }
  return data;
}

export const api = {
  baseUrl: API_BASE,
  health: () => request("/health"),
  metrics: () => request("/metrics"),
  events: () => request("/events?limit=50"),
  dlq: () => request("/dlq?limit=50"),
  submitEvent: (event) =>
    request("/events", {
      method: "POST",
      body: JSON.stringify(event)
    }),
  replayEvent: (eventId) =>
    request("/events/replay", {
      method: "POST",
      body: JSON.stringify({ eventId })
    })
};
