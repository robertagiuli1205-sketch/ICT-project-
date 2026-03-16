from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field, StrictBool, StrictFloat, StrictStr


class ErrorResponse(BaseModel):
    """Standardised error response."""

    error_code: StrictStr
    detail: StrictStr
    timestamp: StrictStr


class ClassificationResponse(BaseModel):
    """Output model for /classify endpoint."""

    classification: StrictStr
    level: Optional[StrictStr] = None
    source: StrictStr
    reasoning: StrictStr
    dora_refs: List[StrictStr]
    actions: List[StrictStr]
    contract_notes: StrictStr
    from_registry: StrictBool
    confidence: StrictFloat
    processed_at: StrictStr


class QuestionFlowItem(BaseModel):
    """Single question definition."""

    id: StrictStr
    text: StrictStr
    type: StrictStr
    options: Optional[list[StrictStr]] = None


class QuestionFlowResponse(BaseModel):
    """Response wrapper for /questions."""

    lang: StrictStr
    questions: list[QuestionFlowItem]


class ContractOut(BaseModel):
    """Single contract representation in listing."""

    id: int
    supplier_name: StrictStr
    service_type: StrictStr
    classification: StrictStr
    level: Optional[StrictStr]
    dora_refs: list[StrictStr] | None
    actions: list[StrictStr] | None
    notes: Optional[StrictStr]
    confirmed: bool
    created_at: datetime
    updated_at: datetime


class ContractsListResponse(BaseModel):
    """Paginated list of contracts."""

    items: list[ContractOut]
    total: int
    page: int
    limit: int


class HealthStatus(BaseModel):
    """Health check response."""

    status: StrictStr
    db_ok: StrictBool
    ai_reachable: StrictBool
    timestamp: StrictStr

