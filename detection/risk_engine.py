from datetime import datetime, timezone

from shared.risk_schemas import (
    BehavioralFeatures,
    RiskIndicator,
    RiskResult
)


def calculate_risk(features: BehavioralFeatures):

    indicators = []

    scale = 10 / features.window_seconds

    def add_indicator(name, points, description):

        indicators.append(
            RiskIndicator(
                name=name,
                points=points,
                description=description
            )
        )

    if features.files_modified * scale >= 30:

        add_indicator(
            "High modification activity",
            30,
            f"{features.files_modified} modification "
            f"events in {features.window_seconds} seconds"
        )

    if features.files_renamed * scale >= 15:

        add_indicator(
            "High rename activity",
            25,
            f"{features.files_renamed} rename events"
        )

    if features.extension_changes * scale >= 5:

        add_indicator(
            "Extension changes",
            25,
            f"{features.extension_changes} extension changes"
        )

    if features.unique_files * scale >= 25:

        add_indicator(
            "Large file coverage",
            15,
            f"{features.unique_files} unique file paths"
        )

    if features.files_deleted * scale >= 10:

        add_indicator(
            "Deletion activity",
            5,
            f"{features.files_deleted} deletion events"
        )

    score = min(
        100,
        sum(item.points for item in indicators)
    )

    if score >= 75:
        severity = "CRITICAL"
        classification = "RANSOMWARE_LIKE"

    elif score >= 50:
        severity = "HIGH"
        classification = "HIGH_RISK_ACTIVITY"

    elif score >= 25:
        severity = "SUSPICIOUS"
        classification = "BEHAVIORAL_ANOMALY"

    else:
        severity = "NORMAL"
        classification = "LOW_RISK_ACTIVITY"

    return RiskResult(
        host=features.host,
        timestamp=datetime.now(timezone.utc),
        risk_score=score,
        severity=severity,
        classification=classification,
        indicators=indicators,
        features=features
    )