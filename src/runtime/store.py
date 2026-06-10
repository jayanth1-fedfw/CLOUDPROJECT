from contextlib import contextmanager
import json
import os
import sqlite3
import tempfile
import threading
from pathlib import Path
from typing import Any

from shared.models import now_iso


class EventStore:
    def __init__(self, database_path: str | Path | None = None) -> None:
        default_data_dir = Path(os.getenv("DATA_DIR", Path(tempfile.gettempdir()) / "event-platform"))
        self.database_path = Path(database_path or default_data_dir / "events.db")
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self._init_database()

    def record_event(self, event: dict[str, Any], status: str, processor: str, message: str = "") -> None:
        with self._connect() as connection:
            connection.execute(
                """
                INSERT INTO events (
                    event_id, event_type, tenant_id, correlation_id, status,
                    processor, message, payload, created_at, updated_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(event_id) DO UPDATE SET
                    status = excluded.status,
                    processor = excluded.processor,
                    message = excluded.message,
                    updated_at = excluded.updated_at
                """,
                (
                    event["eventId"],
                    event["eventType"],
                    event.get("tenantId", "default"),
                    event.get("correlationId", ""),
                    status,
                    processor,
                    message,
                    json.dumps(event.get("payload", {})),
                    event.get("createdAt", now_iso()),
                    now_iso(),
                ),
            )

    def get_event(self, event_id: str) -> dict[str, Any] | None:
        with self._connect() as connection:
            row = connection.execute("SELECT * FROM events WHERE event_id = ?", (event_id,)).fetchone()
        return self._row_to_event(row) if row else None

    def list_events(self, limit: int = 50, status: str | None = None) -> list[dict[str, Any]]:
        limit = max(1, min(limit, 200))
        if status:
            query = "SELECT * FROM events WHERE status = ? ORDER BY updated_at DESC LIMIT ?"
            params: tuple[Any, ...] = (status.upper(), limit)
        else:
            query = "SELECT * FROM events ORDER BY updated_at DESC LIMIT ?"
            params = (limit,)
        with self._connect() as connection:
            rows = connection.execute(query, params).fetchall()
        return [self._row_to_event(row) for row in rows]

    def claim_event(self, event_id: str, processor: str) -> bool:
        key = f"{processor}#{event_id}"
        try:
            with self._connect() as connection:
                connection.execute(
                    "INSERT INTO idempotency (idempotency_key, event_id, processor, created_at) VALUES (?, ?, ?, ?)",
                    (key, event_id, processor, now_iso()),
                )
            return True
        except sqlite3.IntegrityError:
            return False

    def add_dlq_event(self, event: dict[str, Any], reason: str) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                INSERT INTO dlq (event_id, event_type, payload, reason, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    event["eventId"],
                    event["eventType"],
                    json.dumps(event),
                    reason,
                    now_iso(),
                ),
            )

    def list_dlq_events(self, limit: int = 50) -> list[dict[str, Any]]:
        limit = max(1, min(limit, 200))
        with self._connect() as connection:
            rows = connection.execute("SELECT * FROM dlq ORDER BY created_at DESC LIMIT ?", (limit,)).fetchall()
        return [
            {
                "id": row["id"],
                "eventId": row["event_id"],
                "eventType": row["event_type"],
                "payload": json.loads(row["payload"]),
                "reason": row["reason"],
                "createdAt": row["created_at"],
            }
            for row in rows
        ]

    def metrics(self) -> dict[str, Any]:
        with self._connect() as connection:
            rows = connection.execute("SELECT status, COUNT(*) AS count FROM events GROUP BY status").fetchall()
            dlq_count = connection.execute("SELECT COUNT(*) AS count FROM dlq").fetchone()["count"]
            total = connection.execute("SELECT COUNT(*) AS count FROM events").fetchone()["count"]
        counts = {row["status"].lower(): row["count"] for row in rows}
        return {"total": total, "dlq": dlq_count, "byStatus": counts}

    def _init_database(self) -> None:
        with self._connect() as connection:
            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS events (
                    event_id TEXT PRIMARY KEY,
                    event_type TEXT NOT NULL,
                    tenant_id TEXT NOT NULL,
                    correlation_id TEXT NOT NULL,
                    status TEXT NOT NULL,
                    processor TEXT NOT NULL,
                    message TEXT NOT NULL,
                    payload TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE INDEX IF NOT EXISTS idx_events_status_updated
                ON events(status, updated_at);

                CREATE TABLE IF NOT EXISTS idempotency (
                    idempotency_key TEXT PRIMARY KEY,
                    event_id TEXT NOT NULL,
                    processor TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS dlq (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    event_id TEXT NOT NULL,
                    event_type TEXT NOT NULL,
                    payload TEXT NOT NULL,
                    reason TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                """
            )

    @contextmanager
    def _connect(self):
        with self._lock:
            connection = sqlite3.connect(self.database_path, check_same_thread=False)
            connection.row_factory = sqlite3.Row
        try:
            yield connection
            connection.commit()
        finally:
            connection.close()

    @staticmethod
    def _row_to_event(row: sqlite3.Row) -> dict[str, Any]:
        return {
            "eventId": row["event_id"],
            "eventType": row["event_type"],
            "tenantId": row["tenant_id"],
            "correlationId": row["correlation_id"],
            "status": row["status"],
            "processor": row["processor"],
            "message": row["message"],
            "payload": json.loads(row["payload"]),
            "createdAt": row["created_at"],
            "updatedAt": row["updated_at"],
        }
