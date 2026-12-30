
import os
import socket
import logging
from datetime import datetime, timezone
from pathlib import Path

import requests
from dotenv import load_dotenv

# Load configuration from .env if available
load_dotenv()

# Backend configuration
API_URL = os.getenv("API_URL", "http://127.0.0.1:8000").rstrip("/")
EVENT_ENDPOINT = f"{API_URL}/events"

# Logging configuration
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


def create_event(
    event_type: str,
    file_path: str,
    destination_path: str | None = None
) -> dict:
    """
    Create a standardized file activity event.

    Supported event types:
    file_created, file_modified, file_deleted, file_renamed
    """

    allowed_events = {
        "file_created",
        "file_modified",
        "file_deleted",
        "file_renamed"
    }

    if event_type not in allowed_events:
        raise ValueError(f"Unsupported event type: {event_type}")

    path = Path(file_path)

    event = {
        "host": socket.gethostname(),
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "event_type": event_type,
        "file_path": str(file_path),
        "extension": path.suffix.lower(),
        "process_name": None,
        "pid": None,
        "destination_path": destination_path
    }

    return event


def send_event(event: dict) -> bool:
    """
    Send a security event to the backend API.

    Returns True if successfully delivered,
    otherwise returns False.
    """

    try:
        response = requests.post(
            EVENT_ENDPOINT,
            json=event,
            timeout=5
        )

        response.raise_for_status()

        logger.info(
            "Event successfully sent: %s - %s",
            event["event_type"],
            event["file_path"]
        )

        return True

    except requests.RequestException as error:
        logger.error("Failed to send event: %s", error)
        return False
