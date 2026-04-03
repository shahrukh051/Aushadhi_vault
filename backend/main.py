from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.core.database import engine, Base, SessionLocal
from backend.routers import auth, prescription, dispense, inventory, transactions
from backend.models.models import User, Medicine, RoleEnum

app = FastAPI(title="Aushadhi Vault")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

Base.metadata.create_all(bind=engine)

def seed_data():
    db = SessionLocal()
    try:
        if db.query(User).first() is None:
            db.add(User(rfid_uid="A1B2C3D4", name="John Doe", role=RoleEnum.patient))
            db.add(User(rfid_uid="12345678", name="Meera Sharma", role=RoleEnum.patient))
            db.add(User(rfid_uid="DEADBEEF", name="Dr. Rajesh Kumar", role=RoleEnum.doctor))
            db.add(User(rfid_uid="CAFEBABE", name="Admin", role=RoleEnum.admin))
            db.commit()
        
        if db.query(Medicine).first() is None:
            meds = [
                Medicine(name="Paracetamol", generic_name="Paracetamol", compartment_id=1, stock_quantity=100),
                Medicine(name="Ibuprofen", generic_name="Ibuprofen", compartment_id=2, stock_quantity=80),
                Medicine(name="Cetirizine", generic_name="Cetirizine", compartment_id=3, stock_quantity=60),
                Medicine(name="Amoxicillin", generic_name="Amoxicillin", compartment_id=4, stock_quantity=50),
                Medicine(name="Omeprazole", generic_name="Omeprazole", compartment_id=5, stock_quantity=75),
                Medicine(name="Metformin", generic_name="Metformin", compartment_id=6, stock_quantity=90),
                Medicine(name="Atorvastatin", generic_name="Atorvastatin", compartment_id=7, stock_quantity=45),
                Medicine(name="Amlodipine", generic_name="Amlodipine", compartment_id=8, stock_quantity=8, min_stock_alert=10)
            ]
            db.add_all(meds)
            db.commit()
    finally:
        db.close()

seed_data()

app.include_router(auth.router)
app.include_router(prescription.router)
app.include_router(dispense.router)
app.include_router(inventory.router)
app.include_router(transactions.router)

@app.get("/")
def root():
    return {"status": "ok"}
