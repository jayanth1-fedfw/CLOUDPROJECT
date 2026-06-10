import React, { useEffect, useMemo, useState } from "react";
import { createRoot } from "react-dom/client";
import { api } from "./api";
import { sampleEvents } from "./sampleEvents";
import "./styles.css";

function App() {
  const [selectedType, setSelectedType] = useState("order.created");
  const [eventText, setEventText] = useState(JSON.stringify(sampleEvents["order.created"], null, 2));
  const [events, setEvents] = useState([]);
  const [dlq, setDlq] = useState([]);
  const [metrics, setMetrics] = useState({ total: 0, dlq: 0, byStatus: {} });
  const [health, setHealth] = useState("checking");
  const [notice, setNotice] = useState("");
  const [loading, setLoading] = useState(false);

  const processedCount = metrics.byStatus?.processed || 0;
  const failedCount = metrics.byStatus?.failed || 0;
  const receivedCount = metrics.byStatus?.received || 0;

  useEffect(() => {
    refresh();
  }, []);

  function loadSample(type) {
    setSelectedType(type);
    setEventText(JSON.stringify(sampleEvents[type], null, 2));
  }

  async function refresh() {
    setLoading(true);
    try {
      const [healthResult, metricResult, eventResult, dlqResult] = await Promise.all([
        api.health(),
        api.metrics(),
        api.events(),
        api.dlq()
      ]);
      setHealth(healthResult.status);
      setMetrics(metricResult);
      setEvents(eventResult.events || []);
      setDlq(dlqResult.events || []);
      setNotice("Dashboard refreshed.");
    } catch (error) {
      setHealth("offline");
      setNotice(error.message);
    } finally {
      setLoading(false);
    }
  }

  async function submitEvent(event) {
    event.preventDefault();
    setLoading(true);
    try {
      const payload = JSON.parse(eventText);
      const result = await api.submitEvent(payload);
      setNotice(`Accepted ${result.eventType} with id ${result.eventId}.`);
      await refresh();
    } catch (error) {
      setNotice(error.message);
    } finally {
      setLoading(false);
    }
  }

  async function replayEvent(eventId) {
    setLoading(true);
    try {
      await api.replayEvent(eventId);
      setNotice(`Replay queued for ${eventId}.`);
      await refresh();
    } catch (error) {
      setNotice(error.message);
    } finally {
      setLoading(false);
    }
  }

  const statusClass = useMemo(() => (health === "ok" ? "online" : "offline"), [health]);

  return (
    <main className="app-shell">
      <section className="hero">
        <div>
          <p className="eyebrow">Internship Capstone</p>
          <h1>Serverless Event Processing Platform</h1>
          <p className="hero-copy">
            Submit cloud events, process them asynchronously, audit every result, inspect metrics, and replay failures.
          </p>
        </div>
        <div className="status-card">
          <span className={`status-dot ${statusClass}`} />
          <strong>Backend {health}</strong>
          <small>{api.baseUrl}</small>
        </div>
      </section>

      <section className="metrics-grid">
        <Metric label="Total Events" value={metrics.total || 0} />
        <Metric label="Processed" value={processedCount} />
        <Metric label="Received" value={receivedCount} />
        <Metric label="Failed" value={failedCount} />
        <Metric label="DLQ" value={metrics.dlq || 0} />
      </section>

      <section className="workspace-grid">
        <form className="panel" onSubmit={submitEvent}>
          <div className="panel-head">
            <div>
              <p className="eyebrow">Producer</p>
              <h2>Submit Event</h2>
            </div>
            <button type="button" onClick={refresh} disabled={loading}>
              Refresh
            </button>
          </div>

          <div className="sample-row">
            {Object.keys(sampleEvents).map((type) => (
              <button
                key={type}
                type="button"
                className={selectedType === type ? "active" : ""}
                onClick={() => loadSample(type)}
              >
                {type}
              </button>
            ))}
          </div>

          <textarea value={eventText} onChange={(event) => setEventText(event.target.value)} rows={18} />
          <button className="primary" type="submit" disabled={loading}>
            {loading ? "Working..." : "Submit Event"}
          </button>
          {notice && <p className="notice">{notice}</p>}
        </form>

        <section className="panel">
          <div className="panel-head">
            <div>
              <p className="eyebrow">Audit</p>
              <h2>Recent Events</h2>
            </div>
          </div>
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Event</th>
                  <th>Status</th>
                  <th>Processor</th>
                  <th>Message</th>
                </tr>
              </thead>
              <tbody>
                {events.map((event) => (
                  <tr key={event.eventId}>
                    <td>
                      <strong>{event.eventType}</strong>
                      <small>{event.eventId}</small>
                    </td>
                    <td>
                      <span className={`badge ${event.status?.toLowerCase()}`}>{event.status}</span>
                    </td>
                    <td>{event.processor}</td>
                    <td>{event.message}</td>
                  </tr>
                ))}
                {!events.length && (
                  <tr>
                    <td colSpan="4">No events yet. Submit a sample event to begin.</td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </section>
      </section>

      <section className="panel">
        <div className="panel-head">
          <div>
            <p className="eyebrow">Recovery</p>
            <h2>Dead Letter Queue</h2>
          </div>
        </div>
        <div className="dlq-list">
          {dlq.map((item) => (
            <article key={item.id} className="dlq-card">
              <div>
                <strong>{item.eventType}</strong>
                <small>{item.eventId}</small>
                <p>{item.reason}</p>
              </div>
              <button onClick={() => replayEvent(item.eventId)} disabled={loading}>
                Replay
              </button>
            </article>
          ))}
          {!dlq.length && <p className="empty">No failed events in DLQ.</p>}
        </div>
      </section>
    </main>
  );
}

function Metric({ label, value }) {
  return (
    <article className="metric-card">
      <span>{label}</span>
      <strong>{value}</strong>
    </article>
  );
}

createRoot(document.getElementById("root")).render(<App />);
