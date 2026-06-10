import unittest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from shared.models import PlatformEvent


class PlatformEventTests(unittest.TestCase):
    def test_valid_event_is_normalized(self) -> None:
        event = PlatformEvent.from_dict(
            {
                "eventType": "order.created",
                "source": "unit-test",
                "tenantId": "tenant-1",
                "payload": {"orderId": "ORD-1", "amount": 100},
            }
        )

        self.assertEqual(event.event_type, "order.created")
        self.assertEqual(event.tenant_id, "tenant-1")
        self.assertIn("eventId", event.to_dict())

    def test_invalid_event_type_fails(self) -> None:
        with self.assertRaises(ValueError):
            PlatformEvent.from_dict({"eventType": "unknown", "payload": {}})

    def test_payload_must_be_object(self) -> None:
        with self.assertRaises(ValueError):
            PlatformEvent.from_dict({"eventType": "order.created", "payload": "bad"})


if __name__ == "__main__":
    unittest.main()

