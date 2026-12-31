
from datetime import datetime, timezone
from pathlib import Path, PureWindowsPath
from typing import Any


def _event_value(event: Any, key: str, default=None):
    """Read a field from either a dictionary or an event object."""
    if isinstance(event, dict):
        return event.get(key, default)

    return getattr(event, key, default)


def _parse_timestamp(value):
    """Convert an ISO timestamp into an aware UTC datetime."""
    if not value:
        return None

    if isinstance(value, datetime):
        timestamp = value
    else:
        try:
            timestamp = datetime.fromisoformat(
                str(value).replace("Z", "+00:00")
            )
        except (ValueError, TypeError):
            return None

    if timestamp.tzinfo is None:
        timestamp = timestamp.replace(tzinfo=timezone.utc)

    return timestamp.astimezone(timezone.utc)


def _get_suffix(file_path: str) -> str:
    """Extract extensions consistently for Windows and POSIX paths."""
    return PureWindowsPath(file_path).suffix.lower() or Path(file_path).suffix.lower()


def extract_features(
    events: list,
    host: str,
    window_seconds: int = 10
) -> dict:
    """
    Extract behavioral features from endpoint file activity events.

    Supported events:
    file_created, file_modified, file_deleted, file_renamed

    Returns a dictionary compatible with BehavioralFeatures.
    """

    if not host or not host.strip():
        raise ValueError("host must not be empty")

    if window_seconds <= 0:
        raise ValueError("window_seconds must be greater than zero")

    parsed_events = []

    for event in events:
        event_host = _event_value(event, "host")

        if event_host != host:
            continue

        timestamp = _parse_timestamp(
            _event_value(event, "timestamp")
        )

        parsed_events.append((event, timestamp))

    valid_timestamps = [
        timestamp
        for _, timestamp in parsed_events
        if timestamp is not None
    ]

    # Use the newest event as the end of the analysis window.
    reference_time = max(valid_timestamps) if valid_timestamps else None

    counts = {
        "files_created": 0,
        "files_modified": 0,
        "files_deleted": 0,
        "files_renamed": 0,
        "extension_changes": 0
    }

    unique_files = set()
    directories = set()

    for event, timestamp in parsed_events:

        # Exclude events outside the requested time window.
        if reference_time and timestamp:
            age = (reference_time - timestamp).total_seconds()

            if age > window_seconds:
                continue

        event_type = _event_value(event, "event_type", "")
        file_path = _event_value(event, "file_path", "")
        destination = _event_value(
            event, "destination_path", None
        )

        if event_type == "file_created":
            counts["files_created"] += 1

        elif event_type == "file_modified":
            counts["files_modified"] += 1

        elif event_type == "file_deleted":
            counts["files_deleted"] += 1

        elif event_type == "file_renamed":
            counts["files_renamed"] += 1

            if destination:
                old_ext = _get_suffix(file_path)
                new_ext = _get_suffix(destination)

                if old_ext != new_ext:
                    counts["extension_changes"] += 1

        else:
            continue

        if file_path:
            unique_files.add(file_path)

            parent = str(
                PureWindowsPath(file_path).parent
            )
            directories.add(parent)

        if destination:
            unique_files.add(destination)

            parent = str(
                PureWindowsPath(destination).parent
            )
            directories.add(parent)

    return {
        "host": host,
        "window_seconds": window_seconds,
        **counts,
        "unique_files": len(unique_files),
        "directories_affected": len(directories)
    }
