from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List
from backend.core.database import get_db
from backend.models.models import User, Prescription, PrescriptionItem, Medicine, Transaction, DispenseItem, InventoryLog, TransactionStatus, ActionEnum
from backend.services.esp32_service import esp32
import uuid
import datetime

router = APIRouter(prefix="/api/dispense", tags=["dispense"])

class DispenseRequest(BaseModel):
    user_id: int
    prescription_id: int

@router.post("/prescribe")
def dispense_prescription(req: DispenseRequest, db: Session = Depends(get_db)):
    # 1. Verify user
    user = db.query(User).filter(User.id == req.user_id).first()
    if not user or not user.is_active:
        raise HTTPException(400, "User invalid or inactive")
        
    # 2. Verify prescription belongs to user
    rx = db.query(Prescription).filter(Prescription.id == req.prescription_id, Prescription.user_id == req.user_id).first()
    if not rx:
        raise HTTPException(400, "Prescription not found")
        
    # 3. Check AI validation
    if rx.ai_validation_status != "approved" or not rx.is_valid:
        raise HTTPException(400, "Prescription not approved")
        
    # 4. Check if already dispensed
    if rx.is_dispensed:
        raise HTTPException(400, "Already dispensed")
        
    items = db.query(PrescriptionItem).filter(PrescriptionItem.prescription_id == rx.id, PrescriptionItem.is_approved == True).all()
    
    # 5 & 6. Match and check stock
    dispense_plan = []
    for item in items:
        med = db.query(Medicine).filter(Medicine.name == item.medicine_name, Medicine.is_available == True).first()
        if not med:
            raise HTTPException(400, f"Medicine {item.medicine_name} not available in system")
        if med.stock_quantity < item.quantity:
            qty_to_dispense = min(item.quantity, med.stock_quantity)
            if qty_to_dispense == 0:
                raise HTTPException(400, f"Out of stock for {item.medicine_name}")
        else:
            qty_to_dispense = item.quantity
            
        dispense_plan.append((item, med, qty_to_dispense))
        
    # 7. Create Transaction
    trx_id = str(uuid.uuid4())
    trx = Transaction(
        transaction_id=trx_id,
        user_id=user.id,
        prescription_id=rx.id,
        status=TransactionStatus.processing,
        total_items=len(dispense_plan)
    )
    db.add(trx)
    db.commit()
    db.refresh(trx)
    
    # 8-10. Processing Loop
    success_count = 0
    failure_reason = None
    
    for item, med, qty in dispense_plan:
        esp32_res = esp32.dispense_medicine(med.compartment_id, qty, trx_id)
        
        if esp32_res.get("status") == "ok":
            dispensed_qty = esp32_res.get("dispensed", qty)
            
            # Deduct stock
            med.stock_quantity -= dispensed_qty
            
            d_item = DispenseItem(
                transaction_id=trx_id,
                medicine_id=med.id,
                quantity_requested=item.quantity,
                quantity_dispensed=dispensed_qty,
                dispense_success=True,
                sensor_confirmed=esp32_res.get("ir_sensor", False),
                dispensed_at=datetime.datetime.utcnow()
            )
            db.add(d_item)
            
            inv_log = InventoryLog(
                medicine_id=med.id,
                action=ActionEnum.dispense,
                quantity_change=-dispensed_qty,
                quantity_before=med.stock_quantity + dispensed_qty,
                quantity_after=med.stock_quantity,
                reference_id=trx_id
            )
            db.add(inv_log)
            success_count += 1
        else:
            failure_reason = esp32_res.get("message", "Hardware Error")
            break
            
    if success_count == len(dispense_plan):
        trx.status = TransactionStatus.dispensed
        trx.hardware_confirmed = True
        trx.completed_at = datetime.datetime.utcnow()
        rx.is_dispensed = True
        esp32.buzzer_alert("success")
        db.commit()
        return {"status": "success", "transaction_id": trx_id}
    else:
        trx.status = TransactionStatus.failed
        trx.failure_reason = failure_reason
        trx.completed_at = datetime.datetime.utcnow()
        esp32.buzzer_alert("error")
        db.commit()
        return {"status": "failed", "reason": failure_reason, "transaction_id": trx_id}
