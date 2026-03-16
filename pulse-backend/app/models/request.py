from __future__ import annotations

from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field, StrictBool, StrictStr, field_validator


class ClassifyRequest(BaseModel):
    """Input model for /classify endpoint."""

    session_id: UUID = Field(..., description="Sessione anonima utente (UUID v4).")
    supplier_name: StrictStr = Field(..., max_length=255)
    service_description: StrictStr = Field(..., max_length=1000)
    free_text: StrictStr = Field(..., max_length=4000)

    model_config = {
        "extra": "forbid",
        "strict": True,
    }


class ContractsQuery(BaseModel):
    """Query parameters for contracts listing."""

    classification: Optional[StrictStr] = Field(default=None)
    level: Optional[StrictStr] = Field(default=None)
    supplier: Optional[StrictStr] = Field(default=None)
    page: int = Field(1, ge=1)
    limit: int = Field(20, ge=1, le=100)

    model_config = {
        "extra": "forbid",
        "strict": True,
    }


class ContractCreate(BaseModel):
    """Input model for creating a new contract registry entry."""

    supplier_name: StrictStr = Field(..., max_length=255)
    service_type: StrictStr = Field(..., max_length=255)
    classification: StrictStr = Field(..., pattern="^(ICT|NON-ICT)$")
    level: Optional[StrictStr] = Field(
        default=None, pattern="^(critico|standard)$"
    )
    dora_refs: list[StrictStr] = Field(default_factory=list)
    actions: list[StrictStr] = Field(default_factory=list)
    confirmed_by: StrictStr = Field(..., max_length=255)
    notes: Optional[StrictStr] = Field(default=None, max_length=2000)

    model_config = {
        "extra": "forbid",
        "strict": True,
    }

    @field_validator("level")
    @classmethod
    def validate_level(cls, v: Optional[str], info):
        """Ensure level is only set for ICT classification."""

        classification = info.data.get("classification")
        if v and classification != "ICT":
            raise ValueError("level può essere impostato solo se classification=ICT")
        return v


class LogEntry(BaseModel):
    """Input model for /log endpoint (already anonymised)."""

    session_id: UUID
    classification: StrictStr
    is_ict: StrictBool
    is_critical: StrictBool
    has_ai_fallback: StrictBool
    user_agent_hash: StrictStr

    model_config = {
        "extra": "forbid",
        "strict": True,
    }

