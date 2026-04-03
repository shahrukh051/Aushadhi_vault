import serial
import json
import random
import logging
from backend.core.config import settings

class ESP32Service:
    def __init__(self):
        self.is_simulation = False
        try:
            self.ser = serial.Serial(settings.SERIAL_PORT, settings.SERIAL_BAUD, timeout=3)
            logging.info(f"Connected to ESP32 on {settings.SERIAL_PORT}")
        except Exception as e:
            self.is_simulation = True
            logging.info(f"Failed to connect to Serial: {e}. Running in SIMULATION MODE.")

    def run_command(self, cmd_dict):
        if self.is_simulation:
            return self._simulate(cmd_dict)
            
        try:
            cmd_str = json.dumps(cmd_dict) + "\n"
            self.ser.write(cmd_str.encode('utf-8'))
            resp = self.ser.readline().decode('utf-8').strip()
            return json.loads(resp)
        except Exception as e:
            logging.error(f"Serial command failed: {e}")
            return {"status": "error", "message": str(e)}

    def dispense_medicine(self, compartment: int, quantity: int, transaction_id: str):
        cmd = {
            "action": "dispense",
            "compartment": compartment,
            "quantity": quantity,
            "transaction_id": transaction_id
        }
        return self.run_command(cmd)

    def read_rfid(self):
        return self.run_command({"action": "read_rfid"})

    def buzzer_alert(self, alert_type: str):
        return self.run_command({"action": "buzzer", "type": alert_type})

    def check_sensor(self, compartment: int):
        return self.run_command({"action": "check_sensor", "compartment": compartment})

    def get_status(self):
        return self.run_command({"action": "status"})

    def _simulate(self, cmd_dict):
        action = cmd_dict.get("action")
        if action == "dispense":
            success = random.random() < 0.95
            qty = cmd_dict.get("quantity", 0)
            if success:
                return {
                    "status": "ok",
                    "dispensed": qty,
                    "ir_sensor": True,
                    "weight_grams": qty * random.uniform(0.4, 1.2)
                }
            else:
                return {
                    "status": "error",
                    "dispensed": min(qty - 1, 0),
                    "ir_sensor": False,
                    "message": "Servo jam detected"
                }
        elif action == "read_rfid":
            return {"status": "ok", "uid": "A1B2C3D4"}
        elif action == "buzzer":
            return {"status": "ok"}
        elif action == "status":
            return {"status": "ok", "simulation": True}
        
        return {"status": "error", "message": "Unknown action in sim"}

esp32 = ESP32Service()
