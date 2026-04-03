import re
from datetime import datetime, timedelta

APPROVED_FORMULARY = [
    "Paracetamol", "Ibuprofen", "Cetirizine", "Amoxicillin", 
    "Omeprazole", "Metformin", "Atorvastatin", "Amlodipine"
]

CONTROLLED_SUBSTANCES = ["Tramadol", "Codeine", "Alprazolam"]

MAX_DAILY_DOSAGE_MG = {
    "Paracetamol": 4000,
    "Ibuprofen": 3200,
    "Cetirizine": 10,
    "Amoxicillin": 3000,
    "Omeprazole": 40,
    "Metformin": 2000,
    "Atorvastatin": 80,
    "Amlodipine": 10
}

DANGEROUS_PAIRS = [
    {"Omeprazole", "Clopidogrel"},
    {"Atorvastatin", "Clarithromycin"}
]

class PrescriptionValidator:
    def __init__(self):
        pass

    def validate(self, prescription_data, items_data):
        notes = []
        rule_errors = {
            1: False,
            2: False,
            3: False,
            4: False,
            5: False,
            6: False,
            7: False
        }
        score = 1.0

        # Rule 1: Doctor registration number format check
        doc_reg = prescription_data.get("doctor_registration", "")
        # Format check: e.g. MH2019/12345
        if not re.match(r"^[A-Z]{2}\d{4}/\d+$", doc_reg):
            rule_errors[1] = True
            notes.append("Rule 1 Failed: Invalid doctor registration format.")
            score -= 0.3

        # Rule 2: Prescription date must be within 30 days, not in future
        date_str = prescription_data.get("prescription_date", "")
        try:
            p_date = datetime.strptime(date_str, "%Y-%m-%d").date()
            today = datetime.now().date()
            if p_date > today:
                rule_errors[2] = True
                notes.append("Rule 2 Failed: Prescription date is in the future.")
                score -= 0.2
            elif (today - p_date).days > 30:
                rule_errors[2] = True
                notes.append("Rule 2 Failed: Prescription is older than 30 days.")
                score -= 0.2
        except ValueError:
            rule_errors[2] = True
            notes.append("Rule 2 Failed: Invalid date format.")
            score -= 0.2

        medicines_in_prescription = set()
        
        for item in items_data:
            med_name = item.get("medicine_name", "")
            quantity = item.get("quantity", 0)
            medicines_in_prescription.add(med_name)

            # Rule 3: Whitelist check
            if med_name not in APPROVED_FORMULARY:
                rule_errors[3] = True
                notes.append(f"Rule 3 Failed: {med_name} is not in approved formulary.")
                score -= 0.1

            # Rule 4: Daily dosage check
            # For simplicity, if we pass dosage in format "500mg" and frequency "2 times"
            dosage_str = item.get("dosage", "0mg")
            frequency_str = item.get("frequency", "1 time")
            try:
                dosage_val = int(re.sub(r"\D", "", dosage_str))
                freq_val = int(re.sub(r"\D", "", frequency_str))
                daily_dosage = dosage_val * freq_val
                
                max_allowed = MAX_DAILY_DOSAGE_MG.get(med_name, float('inf'))
                if daily_dosage > max_allowed:
                    rule_errors[4] = True
                    notes.append(f"Rule 4 Failed: {med_name} daily dosage ({daily_dosage}mg) exceeds max safe limit.")
                    score -= 0.3
            except ValueError:
                notes.append(f"Warning: Could not parse dosage/frequency for {med_name}")

            # Rule 5: Quantity per dispense limit
            if quantity > 30:
                rule_errors[5] = True
                notes.append(f"Rule 5 Failed: Quantity for {med_name} ({quantity}) exceeds 30 units.")
                score -= 0.1

            # Rule 7: Controlled substances check
            if med_name in CONTROLLED_SUBSTANCES:
                rule_errors[7] = True
                notes.append(f"Rule 7 Failed: {med_name} is a controlled substance.")
                score -= 0.4

        # Rule 6: Drug interactions check
        for pair in DANGEROUS_PAIRS:
            if pair.issubset(medicines_in_prescription):
                rule_errors[6] = True
                notes.append(f"Rule 6 Failed: Dangerous interaction detected between {', '.join(pair)}.")
                score -= 0.2
                
        # Calculate final AI score limits (0.0 to 1.0)
        score = max(0.0, min(1.0, score))
        
        # Determine status based on prompt criteria
        # Threshold for "approved" = ai_score >= 0.80 and no Rule errors from 1, 4, 7
        if rule_errors[1] or rule_errors[4] or rule_errors[7]:
            status = "rejected"
        else:
            has_any_error = any(rule_errors.values())
            if score >= 0.80 and not has_any_error:
                status = "approved"
            else:
                status = "manual_review"
                
        return score, status, "; ".join(notes), rule_errors
