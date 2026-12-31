
from datetime import datetime, timezone

from detection.features import extract_features


def test_extract_file_activity_features():

    now = datetime.now(timezone.utc).isoformat()

    events = [
        {
            "host": "TEST-PC",
            "timestamp": now,
            "event_type": "file_modified",
            "file_path": r"C:\Lab\file1.txt"
        },
        {
            "host": "TEST-PC",
            "timestamp": now,
            "event_type": "file_modified",
            "file_path": r"C:\Lab\file2.txt"
        },
        {
            "host": "TEST-PC",
            "timestamp": now,
            "event_type": "file_renamed",
            "file_path": r"C:\Lab\file3.txt",
            "destination_path": r"C:\Lab\file3.locked"
        },
        {
            "host": "OTHER-PC",
            "timestamp": now,
            "event_type": "file_deleted",
            "file_path": r"C:\Lab\other.txt"
        }
    ]

    result = extract_features(
        events,
        host="TEST-PC",
        window_seconds=10
    )

    assert result["files_modified"] == 2
    assert result["files_renamed"] == 1
    assert result["extension_changes"] == 1
    assert result["files_deleted"] == 0
    assert result["unique_files"] == 4
    assert result["directories_affected"] == 1


def test_empty_events():

    result = extract_features(
        [],
        host="TEST-PC"
    )

    assert result["files_modified"] == 0
    assert result["files_renamed"] == 0
    assert result["unique_files"] == 0


def test_invalid_window():

    try:
        extract_features([], "TEST-PC", 0)
        assert False, "Expected ValueError"
    except ValueError:
        pass
