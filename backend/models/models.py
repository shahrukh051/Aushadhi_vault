from sqlalchemy import Column, Integer, String, Boolean, Float, DateTime, ForeignKey, Enum
from sqlalchemy.orm import relationship
import enum
import datetime
from backend.core.database import Base

class RoleEnum(str, enum.Enum):
    patient = "patient"
    doctor = "doctor"
    admin = "admin"

class TransactionStatus(str, enum.Enum):
    pending = "pending"
    processing = "processing"
    dispensed = "dispensed"
    failed = "failed"

class ActionEnum(str, enum.Enum):
    dispense = "dispense"
    restock = "restock"
    adjustment = "adjustment"

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    rfid_uid = Column(String, unique=True, index=True)
    name = Column(String)
    age = Column(Integer)
    gender = Column(String)
    phone = Column(String)
    role = Column(Enum(RoleEnum), default=RoleEnum.patient)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    last_seen = Column(DateTime, default=datetime.datetime.utcnow)

class Medicine(Base):
    __tablename__ = "medicines"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    generic_name = Column(String)
    category = Column(String)
    dosage_strength = Column(String)
    compartment_id = Column(Integer, unique=True) # 1-8
    stock_quantity = Column(Integer, default=0)
    min_stock_alert = Column(Integer, default=10)
    is_controlled = Column(Boolean, default=False)
    is_available = Column(Boolean, default=True)
    price_per_unit = Column(Float, default=0.0)

class Prescription(Base):
    __tablename__ = "prescriptions"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    doctor_name = Column(String)
    doctor_registration = Column(String)
    hospital = Column(String)
    prescription_date = Column(DateTime)
    image_path = Column(String, nullable=True)
    ocr_raw_text = Column(String, nullable=True)
    ocr_confidence = Column(Float, nullable=True)
    ai_validation_score = Column(Float, nullable=True)
    ai_validation_status = Column(String, nullable=True)
    ai_validation_notes = Column(String, nullable=True)
    is_valid = Column(Boolean, default=False)
    is_dispensed = Column(Boolean, default=False)

    user = relationship("User")
    items = relationship("PrescriptionItem", back_populates="prescription")

class PrescriptionItem(Base):
    __tablename__ = "prescription_items"
    id = Column(Integer, primary_key=True, index=True)
    prescription_id = Column(Integer, ForeignKey("prescriptions.id"))
    medicine_name = Column(String)
    dosage = Column(String)
    frequency = Column(String)
    duration = Column(String)
    quantity = Column(Integer)
    is_approved = Column(Boolean, default=False)

    prescription = relationship("Prescription", back_populates="items")

class Transaction(Base):
    __tablename__ = "transactions"
    id = Column(Integer, primary_key=True, index=True)
    transaction_id = Column(String, unique=True, index=True) # UUID
    user_id = Column(Integer, ForeignKey("users.id"))
    prescription_id = Column(Integer, ForeignKey("prescriptions.id"), nullable=True)
    status = Column(Enum(TransactionStatus), default=TransactionStatus.pending)
    total_items = Column(Integer, default=0)
    hardware_confirmed = Column(Boolean, default=False)
    weight_verified = Column(Boolean, default=False)
    failure_reason = Column(String, nullable=True)
    initiated_at = Column(DateTime, default=datetime.datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)

class DispenseItem(Base):
    __tablename__ = "dispense_items"
    id = Column(Integer, primary_key=True, index=True)
    transaction_id = Column(String, ForeignKey("transactions.transaction_id"))
    medicine_id = Column(Integer, ForeignKey("medicines.id"))
    quantity_requested = Column(Integer)
    quantity_dispensed = Column(Integer, default=0)
    dispense_success = Column(Boolean, default=False)
    sensor_confirmed = Column(Boolean, default=False)
    dispensed_at = Column(DateTime, nullable=True)

class InventoryLog(Base):
    __tablename__ = "inventory_logs"
    id = Column(Integer, primary_key=True, index=True)
    medicine_id = Column(Integer, ForeignKey("medicines.id"))
    action = Column(Enum(ActionEnum))
    quantity_change = Column(Integer)
    quantity_before = Column(Integer)
    quantity_after = Column(Integer)
    reference_id = Column(String, nullable=True) # Transaction UUID or adjustment reason
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)
