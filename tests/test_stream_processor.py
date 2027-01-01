
from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.database import Base
from backend.models.event import Event
from backend.models.risk import RiskAssessment
from detection.stream_processor import process_host_window


@pytest.fixture
def db_session():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine
    )

    Base.metadata.create_all(bind=engine)

    db = TestingSessionLocal()

    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


def add_event(
    db,
    host,
    event_type,
    file_path,
    timestamp,
    destination_path=None
):
    event = Event(
        host=host,
        event_type=event_type,
        file_path=file_path,
        timestamp=timestamp.isoformat(),
        extension="",
        destination_path=destination_path
    )

    db.add(event)
    db.commit()

    return event


def test_empty_window_returns_none(db_session):
    result = process_host_window(
        db_session,
        host="LAB-PC",
        window_seconds=10
    )

    assert result is None


def test_normal_activity_creates_assessment(db_session):
    now = datetime.now(timezone.utc)

    add_event(
        db_session,
        "LAB-PC",
        "file_created",
        "C:/lab_files/report.txt",
        now
    )

    result = process_host_window(
        db_session,
        host="LAB-PC",
        window_seconds=10
    )

    assert result is not None
    assert result.host == "LAB-PC"
    assert result.severity == "NORMAL"

    stored = db_session.query(RiskAssessment).all()

    assert len(stored) == 1



def test_suspicious_activity_creates_high_risk_assessment(db_session):
    now = datetime.now(timezone.utc)

    for index in range(35):
        add_event(
            db_session,
            "LAB-PC",
            "file_modified",
            f"C:/lab_files/file_{index}.txt",
            now - timedelta(milliseconds=index)
        )

    result = process_host_window(
        db_session,
        host="LAB-PC",
        window_seconds=10
    )

    assert result is not None
    assert result.features.files_modified == 35
    assert result.risk_score >= 30
    assert result.severity == "SUSPICIOUS"


def test_host_isolation(db_session):
    now = datetime.now(timezone.utc)

    add_event(
        db_session,
        "HOST-A",
        "file_modified",
        "C:/lab/a.txt",
        now
    )

    add_event(
        db_session,
        "HOST-B",
        "file_created",
        "C:/lab/b.txt",
        now
    )

    result = process_host_window(
        db_session,
        host="HOST-B",
        window_seconds=10
    )

    assert result is not None
    assert result.host == "HOST-B"
    assert result.features.files_modified == 0


def test_old_events_are_excluded(db_session):
    now = datetime.now(timezone.utc)

    add_event(
        db_session,
        "LAB-PC",
        "file_modified",
        "C:/lab/old.txt",
        now - timedelta(seconds=30)
    )

    add_event(
        db_session,
        "LAB-PC",
        "file_created",
        "C:/lab/new.txt",
        now
    )

    result = process_host_window(
        db_session,
        host="LAB-PC",
        window_seconds=10
    )

    assert result is not None
    assert result.features.files_modified == 0
    assert result.features.files_created == 1


def test_invalid_window_is_rejected(db_session):
    with pytest.raises(ValueError):
        process_host_window(
            db_session,
            host="LAB-PC",
            window_seconds=0
        )
