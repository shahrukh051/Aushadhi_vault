#include <SPI.h>
#include <MFRC522.h>
#include <Servo.h>
#include <HX711.h>
#include <ArduinoJson.h>

#define RST_PIN 4
#define SS_PIN 5
MFRC522 rfid(SS_PIN, RST_PIN);

#define IR_PIN 35
#define BUZZER_PIN 2

#define LOADCELL_DOUT_PIN 16
#define LOADCELL_SCK_PIN 17
HX711 scale;

int servoPins[8] = {13, 12, 14, 27, 26, 25, 33, 32};
Servo servos[8];

void setup() {
  Serial.begin(9600);
  while (!Serial);

  SPI.begin();
  rfid.PCD_Init();
  
  pinMode(IR_PIN, INPUT);
  pinMode(BUZZER_PIN, OUTPUT);
  
  scale.begin(LOADCELL_DOUT_PIN, LOADCELL_SCK_PIN);
  scale.set_scale(2280.f); 
  scale.tare();

  for(int i=0; i<8; i++) {
    servos[i].attach(servoPins[i]);
    servos[i].write(0); // initial closed position
  }
}

void loop() {
  if (Serial.available() > 0) {
    String payload = Serial.readStringUntil('\n');
    StaticJsonDocument<200> doc;
    DeserializationError error = deserializeJson(doc, payload);

    if (error) {
      Serial.println("{\"status\":\"error\",\"message\":\"JSON parse failed\"}");
      return;
    }

    String action = doc["action"];

    if (action == "dispense") {
      int compartment = doc["compartment"];
      int qty = doc["quantity"];
      String txId = doc["transaction_id"];

      if (compartment < 1 || compartment > 8) {
        Serial.println("{\"status\":\"error\",\"message\":\"Invalid compartment\"}");
        return;
      }

      int dispensed_count = 0;
      bool ir_triggered = false;
      
      for(int i=0; i<qty; i++) {
        // Open servo
        servos[compartment-1].write(90);
        delay(500); 
        
        // Wait for drop (IR)
        unsigned long start_time = millis();
        bool dropped = false;
        while(millis() - start_time < 2000) {
          if(digitalRead(IR_PIN) == LOW) { // Assuming LOW is detect
            dropped = true;
            ir_triggered = true;
            break;
          }
        }
        
        // Close servo
        servos[compartment-1].write(0);
        delay(500);

        if(dropped) {
          dispensed_count++;
        }
      }

      float weight = 0;
      if (scale.is_ready()) {
        weight = scale.get_units(5);
      }

      StaticJsonDocument<200> res;
      res["status"] = (dispensed_count == qty) ? "ok" : "partial";
      res["dispensed"] = dispensed_count;
      res["ir_sensor"] = ir_triggered;
      res["weight_grams"] = weight;
      
      serializeJson(res, Serial);
      Serial.println();
      
    } else if (action == "read_rfid") {
      if (rfid.PICC_IsNewCardPresent() && rfid.PICC_ReadCardSerial()) {
        String uidStr = "";
        for (byte i = 0; i < rfid.uid.size; i++) {
          uidStr += String(rfid.uid.uidByte[i] < 0x10 ? "0" : "");
          uidStr += String(rfid.uid.uidByte[i], HEX);
        }
        uidStr.toUpperCase();
        Serial.println("{\"status\":\"ok\",\"uid\":\"" + uidStr + "\"}");
        rfid.PICC_HaltA();
      } else {
        Serial.println("{\"status\":\"error\",\"message\":\"No card\"}");
      }
    } else if (action == "check_sensor") {
       int val = digitalRead(IR_PIN);
       Serial.print("{\"status\":\"ok\",\"ir_value\":");
       Serial.print(val);
       Serial.println("}");
    } else if (action == "buzzer") {
       String type = doc["type"];
       if(type == "success") {
         tone(BUZZER_PIN, 1000, 500);
       } else if (type == "error") {
         tone(BUZZER_PIN, 500, 1000);
       } else {
         tone(BUZZER_PIN, 800, 200);
       }
       Serial.println("{\"status\":\"ok\"}");
    } else if (action == "status") {
       Serial.println("{\"status\":\"ok\",\"ready\":true}");
    }
  }
}
