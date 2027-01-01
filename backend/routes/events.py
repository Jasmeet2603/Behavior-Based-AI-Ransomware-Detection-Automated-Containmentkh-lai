
from datetime import timezone

from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func

from backend.database import get_db
from backend.models.event import Event

from detection.stream_processor import process_host_window

from shared.schemas import (
    SecurityEvent,
    SecurityEventResponse
)

router = APIRouter(
    prefix="/events",
    tags=["Security Events"]
)


@router.post(
    "",
    response_model=SecurityEventResponse,
    status_code=201
)
def create_event(
    event: SecurityEvent,
    db: Session = Depends(get_db)
):
    data = event.model_dump()

    timestamp = event.timestamp

    if timestamp.tzinfo is None:
        timestamp = timestamp.replace(tzinfo=timezone.utc)

    data["timestamp"] = timestamp.astimezone(
        timezone.utc
    ).isoformat()

    new_event = Event(**data)

    try:
        db.add(new_event)
        db.commit()
        db.refresh(new_event)

        # Automatically calculate risk for this host.
        process_host_window(
            db=db,
            host=new_event.host,
            window_seconds=10
        )

        return new_event

    except Exception as error:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"Event processing failed: {str(error)}"
        )


@router.get("", response_model=list[SecurityEventResponse])
def get_events(
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    return (
        db.query(Event)
        .order_by(Event.id.desc())
        .limit(limit)
        .all()
    )


@router.get("/stats")
def get_stats(db: Session = Depends(get_db)):

    total_events = db.query(Event).count()

    total_hosts = db.query(
        func.count(func.distinct(Event.host))
    ).scalar()

    counts = (
        db.query(
            Event.event_type,
            func.count(Event.id)
        )
        .group_by(Event.event_type)
        .all()
    )

    return {
        "total_events": total_events,
        "total_hosts": total_hosts,
        "event_counts": {
            event_type: count
            for event_type, count in counts
        }
    }
