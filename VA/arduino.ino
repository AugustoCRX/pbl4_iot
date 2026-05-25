// Vehicle A — Arduino UNO Placeholder
// This file documents the physical Arduino setup.
// The simulation runs via api.py (FastAPI) + serial_worker.py.
//
// Pin mapping:
//   A0  → Potentiometer (speed simulation)
//   D2  → Brake button (pull-down resistor to GND)
//   D8  → LED Green (normal operation)
//   D9  → LED Red (braking/alert)
//   D10 → SoftwareSerial RX (from Vehicle B D11)
//   D11 → SoftwareSerial TX (to Vehicle B D10)

#include <SoftwareSerial.h>
SoftwareSerial v2v(10, 11); // RX, TX

const int PIN_SPEED = A0;
const int PIN_BRAKE = 2;
const int PIN_LED_GREEN = 8;
const int PIN_LED_RED = 9;

void setup() {
  Serial.begin(9600);
  v2v.begin(4800);
  pinMode(PIN_BRAKE, INPUT);
  pinMode(PIN_LED_GREEN, OUTPUT);
  pinMode(PIN_LED_RED, OUTPUT);
  digitalWrite(PIN_LED_GREEN, HIGH);
}

void loop() {
  int raw = analogRead(PIN_SPEED);
  int speed = map(raw, 0, 1023, 0, 120);
  bool braking = digitalRead(PIN_BRAKE) == HIGH;

  if (braking) {
    digitalWrite(PIN_LED_RED, HIGH);
    digitalWrite(PIN_LED_GREEN, LOW);
    v2v.print("BRAKE:" + String(speed) + "\n");
  } else {
    digitalWrite(PIN_LED_RED, LOW);
    digitalWrite(PIN_LED_GREEN, HIGH);
  }
  delay(500);
}
