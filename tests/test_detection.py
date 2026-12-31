
from detection.rules import detect_suspicious_behavior


def test_normal_activity():
    features = {
        "files_modified": 3,
        "files_renamed": 1,
        "extension_changes": 0,
        "unique_files": 4,
        "files_deleted": 0,
        "directories_affected": 1
    }

    result = detect_suspicious_behavior(features)

    assert result == []


def test_mass_modification_detection():
    features = {
        "files_modified": 40
    }

    result = detect_suspicious_behavior(features)

    assert len(result) == 1
    assert result[0]["name"] == "High modification activity"


def test_extension_change_detection():
    features = {
        "extension_changes": 8
    }

    result = detect_suspicious_behavior(features)

    assert result[0]["severity"] == "CRITICAL"


def test_multiple_suspicious_patterns():
    features = {
        "files_modified": 40,
        "files_renamed": 20,
        "extension_changes": 10,
        "unique_files": 35,
        "files_deleted": 12,
        "directories_affected": 15
    }

    result = detect_suspicious_behavior(features)

    assert len(result) == 6
