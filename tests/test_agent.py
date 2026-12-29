
import pytest

from agent.event_sender import create_event
from agent.file_monitor import RansomwareFileHandler


def test_create_file_event():
    event = create_event(
        event_type="file_created",
        file_path="lab_files/test.txt"
    )

    assert event["event_type"] == "file_created"
    assert event["file_path"] == "lab_files/test.txt"
    assert event["extension"] == ".txt"
    assert event["host"]
    assert event["timestamp"]
    assert event["process_name"] is None
    assert event["pid"] is None


def test_unsupported_event_type():
    with pytest.raises(ValueError):
        create_event(
            event_type="invalid_event",
            file_path="lab_files/test.txt"
        )


def test_file_handler_sends_event(monkeypatch):
    captured_events = []

    def fake_send_event(event):
        captured_events.append(event)
        return True

    monkeypatch.setattr(
        "agent.file_monitor.send_event",
        fake_send_event
    )

    handler = RansomwareFileHandler()
    handler._process_event(
        "file_created",
        "lab_files/test.txt"
    )

    assert len(captured_events) == 1
    assert captured_events[0]["event_type"] == "file_created"
    assert captured_events[0]["file_path"] == "lab_files/test.txt"


def test_rename_event_includes_destination(monkeypatch):
    captured_events = []

    monkeypatch.setattr(
        "agent.file_monitor.send_event",
        lambda event: captured_events.append(event)
    )

    handler = RansomwareFileHandler()
    handler._process_event(
        "file_renamed",
        "lab_files/old.txt",
        destination_path="lab_files/new.txt"
    )

    assert captured_events[0]["event_type"] == "file_renamed"
    assert captured_events[0]["destination_path"] == "lab_files/new.txt"
