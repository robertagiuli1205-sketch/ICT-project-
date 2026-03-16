from sqlalchemy.orm import Session

from app.db.database import Base, SessionLocal, engine
from app.db.seed import seed_contracts
from app.services.registry import fuzzy_find_contract


def setup_module(module):
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    db: Session = SessionLocal()
    try:
      seed_contracts(db)
    finally:
      db.close()


def test_fuzzy_find_contract_core_banking():
    db: Session = SessionLocal()
    try:
        contract, score = fuzzy_find_contract(
            db,
            supplier_name="core banking provider",
            service_type="core banking system",
        )
        assert contract is not None
        assert score >= 0.85
        assert contract.classification == "ICT"
    finally:
        db.close()

