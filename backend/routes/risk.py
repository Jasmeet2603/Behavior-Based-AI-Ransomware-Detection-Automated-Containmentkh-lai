from fastapi import (
    APIRouter,
    Depends,
    Query
)

from sqlalchemy.orm import Session

from backend.database import get_db

from backend.services.risk_service import (
    assess_and_store,
    get_risk_history
)

from shared.risk_schemas import (
    BehavioralFeatures,
    RiskResult
)


router = APIRouter(
    prefix="/risk",
    tags=["Risk Assessment"]
)


@router.post(
    "/assess",
    response_model=RiskResult,
    status_code=201
)
def assess_risk(
    features: BehavioralFeatures,
    db: Session = Depends(get_db)
):

    return assess_and_store(features, db)


@router.get(
    "/history",
    response_model=list[RiskResult]
)
def risk_history(
    host: str | None = None,
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):

    records = get_risk_history(
        db,
        host=host,
        limit=limit
    )

    return [
        RiskResult(
            host=record.host,
            timestamp=record.timestamp,
            risk_score=record.risk_score,
            severity=record.severity,
            classification=record.classification,
            indicators=record.indicators,
            features=record.features
        )
        for record in records
    ]


@router.get(
    "/current",
    response_model=RiskResult | None
)
def current_risk(
    host: str | None = None,
    db: Session = Depends(get_db)
):

    records = get_risk_history(
        db,
        host=host,
        limit=1
    )

    if not records:
        return None

    record = records[0]

    return RiskResult(
        host=record.host,
        timestamp=record.timestamp,
        risk_score=record.risk_score,
        severity=record.severity,
        classification=record.classification,
        indicators=record.indicators,
        features=record.features
    )