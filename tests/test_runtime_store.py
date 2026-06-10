import tempfile
import unittest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from runtime.store import EventStore


class RuntimeStoreTests(unittest.TestCase):
    def test_records_events_and_metrics(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            store = EventStore(Path(temp_dir) / "events.db")
            event = {
                "eventId": "evt-1",
                "eventType": "order.created",
                "tenantId": "tenant-a",
                "correlationId": "corr-1",
                "payload": {"orderId": "ORD-1"},
                "createdAt": "2026-01-01T00:00:00Z",
            }

            store.record_event(event, "PROCESSED", "order-processor", "ok")

            self.assertEqual(store.get_event("evt-1")["status"], "PROCESSED")
            self.assertEqual(store.metrics()["byStatus"]["processed"], 1)

    def test_idempotency_claims_once(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            store = EventStore(Path(temp_dir) / "events.db")

            self.assertTrue(store.claim_event("evt-1", "order-processor"))
            self.assertFalse(store.claim_event("evt-1", "order-processor"))

    def test_dlq_records_failed_event(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            store = EventStore(Path(temp_dir) / "events.db")
            event = {
                "eventId": "evt-2",
                "eventType": "payment.completed",
                "payload": {"status": "FAILED"},
            }

            store.add_dlq_event(event, "paymentId is required")

            dlq_events = store.list_dlq_events()
            self.assertEqual(dlq_events[0]["eventId"], "evt-2")
            self.assertIn("paymentId", dlq_events[0]["reason"])


if __name__ == "__main__":
    unittest.main()

