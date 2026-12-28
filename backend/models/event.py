from sqlalchemy import Column, Integer, String

from backend.database import Base


class Event(Base):
    __tablename__ = "security_events"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    host = Column(String, nullable=False, index=True)

    timestamp = Column(
        String,
        nullable=False,
        index=True
    )

    event_type = Column(
        String,
        nullable=False,
        index=True
    )

    file_path = Column(String, nullable=False)
    extension = Column(String, default="")
    process_name = Column(String, nullable=True)
    pid = Column(Integer, nullable=True)
    destination_path = Column(String, nullable=True)