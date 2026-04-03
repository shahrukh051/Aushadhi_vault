from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from backend.core.database import get_db
from backend.models.models import User
import datetime

router = APIRouter(prefix="/api/auth", tags=["auth"])

class LoginRequest(BaseModel):
    rfid_uid: str

@router.post("/login")
def login(req: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.rfid_uid == req.rfid_uid, User.is_active == True).first()
    if not user:
        raise HTTPException(status_code=401, detail="Invalid RFID or inactive user")
    user.last_seen = datetime.datetime.utcnow()
    db.commit()
    return {"message": "Login successful", "user": {"id": user.id, "name": user.name, "role": user.role.value}}
