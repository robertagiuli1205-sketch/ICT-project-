from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.constants import utc_now_iso
from app.db.database import get_db
from app.models.db import Contract
from app.models.request import ContractCreate, ContractsQuery
from app.models.response import ContractsListResponse, ContractOut
from app.security.auth import get_current_user
from app.services.registry import list_contracts


router = APIRouter(prefix="/api/v1", tags=["contracts"])


@router.get("/contracts", response_model=ContractsListResponse)
def get_contracts(
    classification: str | None = None,
    level: str | None = None,
    supplier: str | None = None,
    page: int = 1,
    limit: int = 20,
    db: Session = Depends(get_db),
    _: str = Depends(get_current_user),
) -> ContractsListResponse:
    """Return the historical contract registry with optional filters."""

    items, total = list_contracts(
        db,
        classification=classification,
        level=level,
        supplier=supplier,
        page=page,
        limit=limit,
    )
    return ContractsListResponse(
        items=[
            ContractOut(
                id=c.id,
                supplier_name=c.supplier_name,
                service_type=c.service_type,
                classification=c.classification,
                level=c.level,
                dora_refs=c.dora_refs or [],
                actions=c.actions or [],
                notes=c.notes,
                confirmed=c.confirmed,
                created_at=c.created_at,
                updated_at=c.updated_at,
            )
            for c in items
        ],
        total=total,
        page=page,
        limit=limit,
    )


@router.post("/contracts", response_model=ContractOut)
def create_contract(
    body: ContractCreate,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
) -> ContractOut:
    """Add a new contract to the registry after user confirmation."""

    contract = Contract(
        supplier_name=body.supplier_name,
        service_type=body.service_type,
        classification=body.classification,
        level=body.level,
        dora_refs=body.dora_refs,
        actions=body.actions,
        notes=body.notes or "",
        confirmed=True,
    )
    db.add(contract)
    db.commit()
    db.refresh(contract)

    return ContractOut(
        id=contract.id,
        supplier_name=contract.supplier_name,
        service_type=contract.service_type,
        classification=contract.classification,
        level=contract.level,
        dora_refs=contract.dora_refs or [],
        actions=contract.actions or [],
        notes=contract.notes,
        confirmed=contract.confirmed,
        created_at=contract.created_at,
        updated_at=contract.updated_at,
    )

