
def detect_suspicious_behavior(features: dict) -> list[dict]:
    """
    Analyze extracted endpoint features and return
    explainable behavioral indicators.

    This is a rule-based detection layer, not a trained ML model.
    """

    indicators = []

    modified = features.get("files_modified", 0)
    renamed = features.get("files_renamed", 0)
    extension_changes = features.get("extension_changes", 0)
    unique_files = features.get("unique_files", 0)
    deleted = features.get("files_deleted", 0)
    directories = features.get("directories_affected", 0)

    def add_indicator(name, severity, description):
        indicators.append({
            "name": name,
            "severity": severity,
            "description": description
        })

    # High file modification activity
    if modified >= 30:
        add_indicator(
            "High modification activity",
            "HIGH",
            f"{modified} files modified in the monitoring window"
        )

    # Rapid file renaming
    if renamed >= 15:
        add_indicator(
            "Mass file renaming",
            "HIGH",
            f"{renamed} file rename events detected"
        )

    # Suspicious extension changes
    if extension_changes >= 5:
        add_indicator(
            "Multiple extension changes",
            "CRITICAL",
            f"{extension_changes} file extensions changed"
        )

    # Widespread file access
    if unique_files >= 25:
        add_indicator(
            "Large file coverage",
            "MEDIUM",
            f"{unique_files} unique file paths affected"
        )

    # Deletion activity
    if deleted >= 10:
        add_indicator(
            "High deletion activity",
            "MEDIUM",
            f"{deleted} deletion events detected"
        )

    # Activity across multiple directories
    if directories >= 10 and unique_files >= 20:
        add_indicator(
            "Widespread directory activity",
            "HIGH",
            f"Activity detected across {directories} directories"
        )

    return indicators
