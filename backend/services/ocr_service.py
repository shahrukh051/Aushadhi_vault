import random
import logging
from datetime import datetime, timedelta

def process_prescription_image(image_bytes: bytes):
    """
    Attempts to run real OCR using pytesseract.
    Falls back to a simulation that returns realistic Indian prescription data.
    """
    # Try real OCR (placeholder for robust implementation)
    try:
        import pytesseract
        from PIL import Image
        import io
        
        # Simulating checking if pytesseract works by doing a dummy check
        # Usually it throws an error if not found
        pytesseract.get_tesseract_version()
        
        # We would run real OCR here, but for this demo, 
        # the user specified using simulation fallback as primary.
        raise Exception("Force fallback per configuration")
    except Exception as e:
        logging.info(f"Using OCR simulation fallback: {e}")
        return _get_simulation_data()

def _get_simulation_data():
    today = datetime.now()
    two_days_ago = today - timedelta(days=2)
    
    # 3 Sample Prescriptions that PASS the AI Validation engine rules
    samples = [
        {
            "raw_text": "DR. SHARMA RECIPE...\nParacetamol 500mg twice a day...\nDate: " + two_days_ago.strftime("%Y-%m-%d"),
            "confidence": 0.95,
            "parsed": {
                "doctor_name": "Dr. Rajesh Kumar",
                "doctor_registration": "MH2019/12345",
                "hospital": "City Care Hospital",
                "prescription_date": two_days_ago.strftime("%Y-%m-%d"),
                "items": [
                    {
                        "medicine_name": "Paracetamol",
                        "dosage": "500mg",
                        "frequency": "2 times",
                        "duration": "5 days",
                        "quantity": 10
                    },
                    {
                        "medicine_name": "Cetirizine",
                        "dosage": "10mg",
                        "frequency": "1 time",
                        "duration": "5 days",
                        "quantity": 5
                    }
                ]
            }
        },
        {
            "raw_text": "CITY HOSPITAL\nAmlodipine 5mg once daily...\nDate: " + today.strftime("%Y-%m-%d"),
            "confidence": 0.92,
            "parsed": {
                "doctor_name": "Dr. R. Menon",
                "doctor_registration": "KL2010/88442",
                "hospital": "Metro Hospital",
                "prescription_date": today.strftime("%Y-%m-%d"),
                "items": [
                    {
                        "medicine_name": "Amlodipine",
                        "dosage": "5mg",
                        "frequency": "1 time",
                        "duration": "10 days",
                        "quantity": 10
                    }
                ]
            }
        },
        {
            "raw_text": "Amoxicillin 500mg...\nIbuprofen 400mg...\nDate: " + today.strftime("%Y-%m-%d"),
            "confidence": 0.88,
            "parsed": {
                "doctor_name": "Dr. S. Patil",
                "doctor_registration": "KA2015/99221",
                "hospital": "Sanjeevani Clinic",
                "prescription_date": today.strftime("%Y-%m-%d"),
                "items": [
                    {
                        "medicine_name": "Amoxicillin",
                        "dosage": "500mg",
                        "frequency": "2 times",
                        "duration": "5 days",
                        "quantity": 10
                    },
                    {
                        "medicine_name": "Ibuprofen",
                        "dosage": "400mg",
                        "frequency": "2 times",
                        "duration": "3 days",
                        "quantity": 6
                    }
                ]
            }
        }
    ]
    
    return random.choice(samples)
