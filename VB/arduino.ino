// Vehicle B — Arduino UNO Placeholder
// Physical setup for the receiving vehicle.
//
// Pin mapping:
//   D5  → Motor DC PWM (via NPN transistor)
//   D6  → Buzzer
//   D7  → LED Red (alert)
//   D10 → SoftwareSerial RX (from Vehicle A D11)
//   D11 → SoftwareSerial TX (to Vehicle A D10)

#include <SoftwareSerial.h>
SoftwareSerial v2v(10, 11);

const int PIN_LED = 7;
const int PIN_BUZZER = 6;
const int PIN_MOTOR = 5;

void setup() {
  Serial.begin(9600);
  v2v.begin(4800);
  pinMode(PIN_LED, OUTPUT);
  pinMode(PIN_BUZZER, OUTPUT);
  pinMode(PIN_MOTOR, OUTPUT);
}

void loop() {
  if (v2v.available()) {
    String msg = v2v.readStringUntil('\n');
    Serial.println("Received: " + msg);
    if (msg.startsWith("BRAKE")) {
      digitalWrite(PIN_LED, HIGH);
      digitalWrite(PIN_BUZZER, HIGH);
      analogWrite(PIN_MOTOR, 80);
      delay(2000);
      digitalWrite(PIN_LED, LOW);
      digitalWrite(PIN_BUZZER, LOW);
      analogWrite(PIN_MOTOR, 200);
    }
  }
}
