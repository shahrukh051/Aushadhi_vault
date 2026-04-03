from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session
from backend.core.database import get_db
from backend.models.models import Prescription, PrescriptionItem
from backend.services.ocr_service import process_prescription_image
from backend.services.ai_validator import PrescriptionValidator
import datetime

router = APIRouter(prefix="/api/prescription", tags=["prescription"])

@router.post("/upload/{user_id}")
async def upload_prescription(user_id: int, file: UploadFile = File(None), db: Session = Depends(get_db)):
    # Using file=None and skipping real file read so simulation can work easily
    content = await file.read() if file else None
    
    data = process_prescription_image(content)
    parsed = data["parsed"]
    
    validator = PrescriptionValidator()
    score, status, notes, rules = validator.validate(parsed, parsed.get("items", []))
    
    new_rx = Prescription(
        user_id=user_id,
        doctor_name=parsed.get("doctor_name"),
        doctor_registration=parsed.get("doctor_registration"),
        hospital=parsed.get("hospital"),
        prescription_date=datetime.datetime.strptime(parsed.get("prescription_date"), "%Y-%m-%d"),
        ocr_raw_text=data["raw_text"],
        ocr_confidence=data["confidence"],
        ai_validation_score=score,
        ai_validation_status=status,
        ai_validation_notes=notes,
        is_valid=(status == "approved")
    )
    db.add(new_rx)
    db.commit()
    db.refresh(new_rx)
    
    for item in parsed.get("items", []):
        rxi = PrescriptionItem(
            prescription_id=new_rx.id,
            medicine_name=item["medicine_name"],
            dosage=item.get("dosage"),
            frequency=item.get("frequency"),
            duration=item.get("duration"),
            quantity=item.get("quantity"),
            is_approved=(status == "approved")
        )
        db.add(rxi)
    
    db.commit()
    return {"message": "Processed", "prescription_id": new_rx.id, "status": status, "score": score, "notes": notes}

@router.get("/user/{user_id}")
def get_user_prescriptions(user_id: int, db: Session = Depends(get_db)):
    rx = db.query(Prescription).filter(Prescription.user_id == user_id).all()
    return rx

@router.get("/{rx_id}")
def get_prescription(rx_id: int, db: Session = Depends(get_db)):
    rx = db.query(Prescription).filter(Prescription.id == rx_id).first()
    if not rx:
        raise HTTPException(404)
    items = db.query(PrescriptionItem).filter(PrescriptionItem.prescription_id == rx.id).all()
    return {"prescription": rx, "items": items}
