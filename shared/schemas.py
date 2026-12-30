from datetime import datetime, timezone
from typing import Literal
from pydantic import BaseModel, Field, ConfigDict


class SecurityEvent(BaseModel):
    host: str = Field(min_length=1)

    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    event_type: Literal[
        "file_created",
        "file_modified",
        "file_deleted",
        "file_renamed"
    ]

    file_path: str = Field(min_length=1)
    extension: str = ""
    process_name: str | None = None
    pid: int | None = None
    destination_path: str | None = None


class SecurityEventResponse(SecurityEvent):
    id: int

    model_config = ConfigDict(from_attributes=True)