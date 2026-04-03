from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.core.database import get_db
from backend.models.models import Medicine, InventoryLog

router = APIRouter(prefix="/api/inventory", tags=["inventory"])

@router.get("/")
def get_inventory(db: Session = Depends(get_db)):
    return db.query(Medicine).all()

@router.get("/logs")
def get_logs(db: Session = Depends(get_db)):
    return db.query(InventoryLog).order_by(InventoryLog.timestamp.desc()).all()
