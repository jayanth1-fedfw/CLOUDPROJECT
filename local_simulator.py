import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from shared.models import PlatformEvent


ROUTES = {
    "order.created": "order-processor",
    "payment.completed": "payment-processor",
    "inventory.low": "inventory-processor",
    "notification.requested": "notification-processor",
}


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the event platform locally without AWS.")
    parser.add_argument("event_file", help="Path to a sample event JSON file.")
    args = parser.parse_args()

    event_data = json.loads(Path(args.event_file).read_text(encoding="utf-8"))
    event = PlatformEvent.from_dict(event_data)
    processor = ROUTES[event.event_type]

    print("Accepted event")
    print(json.dumps(event.to_dict(), indent=2))
    print(f"Routed to: {processor}")
    print("Processed successfully in local simulation.")


if __name__ == "__main__":
    main()
