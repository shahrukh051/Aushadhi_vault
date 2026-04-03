from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.core.database import get_db
from backend.models.models import Transaction, DispenseItem

router = APIRouter(prefix="/api/transactions", tags=["transactions"])

@router.get("/")
def get_transactions(db: Session = Depends(get_db)):
    return db.query(Transaction).order_by(Transaction.initiated_at.desc()).all()

@router.get("/{trx_id}")
def get_transaction(trx_id: str, db: Session = Depends(get_db)):
    trx = db.query(Transaction).filter(Transaction.transaction_id == trx_id).first()
    items = db.query(DispenseItem).filter(DispenseItem.transaction_id == trx_id).all()
    return {"transaction": trx, "items": items}
