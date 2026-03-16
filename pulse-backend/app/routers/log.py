from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.request import LogEntry
from app.security.auth import get_current_user
from app.services.logger import anonymised_log_payload, store_session_log


router = APIRouter(prefix="/api/v1", tags=["log"])


@router.post("/log", status_code=201)
def log_session(
    body: LogEntry,
    db: Session = Depends(get_db),
    _: str = Depends(get_current_user),
) -> dict:
    """Store an already anonymised session log."""

    payload = anonymised_log_payload(
        session_uuid=str(body.session_id),
        classification=body.classification,
        is_ict=body.is_ict,
        is_critical=body.is_critical,
        has_ai_fallback=body.has_ai_fallback,
        user_agent_hash=body.user_agent_hash,
    )
    store_session_log(db, payload)
    return {"status": "ok"}

