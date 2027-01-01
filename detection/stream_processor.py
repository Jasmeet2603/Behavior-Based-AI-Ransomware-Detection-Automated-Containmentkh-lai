
from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from backend.models.event import Event
from backend.services.risk_service import assess_and_store
from detection.features import extract_features
from shared.risk_schemas import BehavioralFeatures, RiskResult


def _parse_event_timestamp(value):
    """Convert a stored event timestamp to aware UTC datetime."""

    if not value:
        return None

    try:
        timestamp = datetime.fromisoformat(
            str(value).replace("Z", "+00:00")
        )
    except (ValueError, TypeError):
        return None

    if timestamp.tzinfo is None:
        timestamp = timestamp.replace(tzinfo=timezone.utc)

    return timestamp.astimezone(timezone.utc)


def process_host_window(
    db: Session,
    host: str,
    window_seconds: int = 10
) -> RiskResult | None:
    """
    Process recent events for one host and store its risk assessment.

    Returns None if no valid events exist in the requested window.
    """

    if not host or not host.strip():
        raise ValueError("host must not be empty")

    if window_seconds <= 0:
        raise ValueError("window_seconds must be greater than zero")

    now = datetime.now(timezone.utc)
    cutoff = now - timedelta(seconds=window_seconds)

    # Fetch events belonging only to this host.
    stored_events = (
        db.query(Event)
        .filter(Event.host == host)
        .order_by(Event.id.desc())
        .all()
    )

    recent_events = []

    for event in stored_events:
        timestamp = _parse_event_timestamp(event.timestamp)

        if timestamp is None:
            continue

        if cutoff <= timestamp <= now:
            recent_events.append(event)

    if not recent_events:
        return None

    # Convert recent events into behavioral features.
    feature_data = extract_features(
        events=recent_events,
        host=host,
        window_seconds=window_seconds
    )

    features = BehavioralFeatures(**feature_data)

    # Reuse the existing risk engine and persistence service.
    return assess_and_store(
        features=features,
        db=db
    )
