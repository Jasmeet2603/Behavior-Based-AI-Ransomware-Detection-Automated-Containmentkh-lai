from shared.risk_schemas import BehavioralFeatures
from detection.risk_engine import calculate_risk


def test_normal_activity():

    features = BehavioralFeatures(
        host="TEST-PC",
        files_modified=5,
        files_renamed=1
    )

    result = calculate_risk(features)

    assert result.risk_score == 0
    assert result.severity == "NORMAL"


def test_suspicious_activity():

    features = BehavioralFeatures(
        host="TEST-PC",
        files_modified=35
    )

    result = calculate_risk(features)

    assert result.risk_score == 30
    assert result.severity == "SUSPICIOUS"


def test_high_risk_activity():

    features = BehavioralFeatures(
        host="TEST-PC",
        files_modified=40,
        files_renamed=20
    )

    result = calculate_risk(features)

    assert result.risk_score == 55
    assert result.severity == "HIGH"


def test_critical_activity():

    features = BehavioralFeatures(
        host="TEST-PC",
        files_modified=60,
        files_renamed=25,
        extension_changes=20,
        unique_files=40
    )

    result = calculate_risk(features)

    assert result.risk_score == 95
    assert result.severity == "CRITICAL"


def test_score_limit():

    features = BehavioralFeatures(
        host="TEST-PC",
        files_modified=100,
        files_renamed=50,
        extension_changes=30,
        unique_files=100,
        files_deleted=20
    )

    result = calculate_risk(features)

    assert result.risk_score == 100


def test_explainability():

    features = BehavioralFeatures(
        host="TEST-PC",
        files_modified=40
    )

    result = calculate_risk(features)

    assert len(result.indicators) == 1

    assert result.indicators[0].points == 30


def test_window_normalization():

    features = BehavioralFeatures(
        host="TEST-PC",
        window_seconds=20,
        files_modified=60
    )

    result = calculate_risk(features)

    assert result.risk_score == 30