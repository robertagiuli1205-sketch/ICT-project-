from datetime import datetime

from sqlalchemy import JSON, Boolean, Column, DateTime, Integer, String, Text

from app.db.database import Base


class Contract(Base):
    """ORM model for the historical contracts registry."""

    __tablename__ = "contracts"

    id = Column(Integer, primary_key=True, index=True)
    supplier_name = Column(String, nullable=False, index=True)
    service_type = Column(String, nullable=False, index=True)
    classification = Column(String, nullable=False)  # 'ICT' or 'NON-ICT'
    level = Column(String, nullable=True)  # 'critico', 'standard', or null
    dora_refs = Column(JSON, nullable=True)
    actions = Column(JSON, nullable=True)
    notes = Column(Text, nullable=True)
    confirmed = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class SessionLog(Base):
    """ORM model for encrypted anonymous session logs."""

    __tablename__ = "session_logs"

    id = Column(Integer, primary_key=True, index=True)
    session_uuid = Column(String, nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    payload_encrypted = Column(Text, nullable=False)

