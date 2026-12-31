from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class BehavioralFeatures(BaseModel):

    host: str = Field(min_length=1)

    window_seconds: int = Field(
        default=10,
        gt=0
    )

    files_created: int = Field(default=0, ge=0)
    files_modified: int = Field(default=0, ge=0)
    files_deleted: int = Field(default=0, ge=0)
    files_renamed: int = Field(default=0, ge=0)

    unique_files: int = Field(default=0, ge=0)

    extension_changes: int = Field(
        default=0,
        ge=0
    )

    directories_affected: int = Field(
        default=0,
        ge=0
    )


class RiskIndicator(BaseModel):

    name: str
    points: int
    description: str


class RiskResult(BaseModel):

    host: str
    timestamp: datetime

    risk_score: int = Field(ge=0, le=100)

    severity: Literal[
        "NORMAL",
        "SUSPICIOUS",
        "HIGH",
        "CRITICAL"
    ]

    classification: str

    indicators: list[RiskIndicator]

    features: BehavioralFeatures