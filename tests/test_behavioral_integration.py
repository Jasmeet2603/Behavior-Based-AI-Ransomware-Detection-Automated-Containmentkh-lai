
from datetime import datetime, timezone

from detection.features import extract_features
from detection.rules import detect_suspicious_behavior

# Partner B's schema and scoring engine
from shared.risk_schemas import BehavioralFeatures
from detection.risk_engine import calculate_risk


def test_behavioral_pipeline():

    now = datetime.now(timezone.utc).isoformat()

    events = []

    # Safe synthetic file activity
    for i in range(35):
        events.append({
            "host": "LAB-PC",
            "timestamp": now,
            "event_type": "file_modified",
            "file_path": f"C:\\Lab\\file{i}.txt"
        })

    for i in range(8):
        events.append({
            "host": "LAB-PC",
            "timestamp": now,
            "event_type": "file_renamed",
            "file_path": f"C:\\Lab\\rename{i}.txt",
            "destination_path": f"C:\\Lab\\rename{i}.locked"
        })

    # Extract features
    extracted = extract_features(
        events,
        host="LAB-PC",
        window_seconds=10
    )

    # Detect suspicious behavior
    indicators = detect_suspicious_behavior(extracted)

    assert len(indicators) > 0

    # Convert to Partner B's schema
    features = BehavioralFeatures(**extracted)

    # Calculate risk
    result = calculate_risk(features)

    assert result.risk_score > 0
    assert result.severity in {
        "NORMAL", "SUSPICIOUS", "HIGH", "CRITICAL"
    }

    print("Extracted features:", extracted)
    print("Behavioral indicators:", indicators)
    print("Risk score:", result.risk_score)
    print("Severity:", result.severity)
