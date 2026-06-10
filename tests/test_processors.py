import unittest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from processors.inventory_processor import process_inventory
from processors.notification_processor import process_notification
from processors.order_processor import process_order
from processors.payment_processor import process_payment


class ProcessorTests(unittest.TestCase):
    def test_order_processor_message(self) -> None:
        message = process_order({"payload": {"orderId": "ORD-1", "amount": 999}})
        self.assertIn("ORD-1", message)

    def test_payment_processor_requires_payment_id(self) -> None:
        with self.assertRaises(ValueError):
            process_payment({"payload": {"status": "SUCCESS"}})

    def test_inventory_processor_message(self) -> None:
        message = process_inventory({"payload": {"sku": "SKU-1", "remaining": 2}})
        self.assertIn("SKU-1", message)

    def test_notification_processor_requires_recipient(self) -> None:
        with self.assertRaises(ValueError):
            process_notification({"payload": {"channel": "email"}})


if __name__ == "__main__":
    unittest.main()

