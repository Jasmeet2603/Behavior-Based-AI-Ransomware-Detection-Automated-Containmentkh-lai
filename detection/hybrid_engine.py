import math


def combine_scores(
    rule_score,
    ml_score=None,
    ml_validated=False
):

    rule_score = float(rule_score)

    if (
        not math.isfinite(rule_score)
        or not 0 <= rule_score <= 100
    ):
        raise ValueError("Invalid rule score")

    if ml_score is None or not ml_validated:

        return {
            "rule_score": rule_score,
            "ml_score": ml_score,
            "risk_score": rule_score,
            "detection_method": "RULE_BASED",
            "ml_used": False
        }

    ml_score = float(ml_score)

    if (
        not math.isfinite(ml_score)
        or not 0 <= ml_score <= 100
    ):
        raise ValueError("Invalid ML score")

    combined = (
        0.6 * rule_score +
        0.4 * ml_score
    )

    final_score = max(
        rule_score,
        combined
    )

    return {
        "rule_score": rule_score,
        "ml_score": ml_score,
        "risk_score": round(final_score, 2),
        "detection_method": "HYBRID",
        "ml_used": True
    }