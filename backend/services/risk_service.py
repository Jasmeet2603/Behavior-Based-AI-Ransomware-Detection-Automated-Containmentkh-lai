from sqlalchemy.orm import Session

from backend.models.risk import RiskAssessment

from detection.risk_engine import calculate_risk

from shared.risk_schemas import BehavioralFeatures


def assess_and_store(
    features: BehavioralFeatures,
    db: Session
):

    result = calculate_risk(features)

    record = RiskAssessment(
        host=result.host,
        timestamp=result.timestamp.isoformat(),
        risk_score=result.risk_score,
        severity=result.severity,
        classification=result.classification,

        indicators=[
            indicator.model_dump()
            for indicator in result.indicators
        ],

        features=result.features.model_dump()
    )

    db.add(record)
    db.commit()
    db.refresh(record)

    return result


def get_risk_history(
    db: Session,
    host=None,
    limit=100
):

    query = db.query(RiskAssessment)

    if host:
        query = query.filter(
            RiskAssessment.host == host
        )

    return (
        query
        .order_by(RiskAssessment.id.desc())
        .limit(limit)
        .all()
    )