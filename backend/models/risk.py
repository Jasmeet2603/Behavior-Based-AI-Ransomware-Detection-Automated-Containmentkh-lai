from sqlalchemy import (
    Column,
    Integer,
    String,
    JSON
)

from backend.database import Base


class RiskAssessment(Base):

    __tablename__ = "risk_assessments"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    host = Column(
        String,
        nullable=False,
        index=True
    )

    timestamp = Column(
        String,
        nullable=False,
        index=True
    )

    risk_score = Column(
        Integer,
        nullable=False
    )

    severity = Column(
        String,
        nullable=False
    )

    classification = Column(
        String,
        nullable=False
    )

    indicators = Column(
        JSON,
        nullable=False
    )

    features = Column(
        JSON,
        nullable=False
    )