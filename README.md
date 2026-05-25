# V2V Vehicle Communication System

Simulates Vehicle-to-Vehicle (V2V) communication between two Arduino-based vehicles.

## Quick Start (Docker)

```bash
cp .env.example .env
docker-compose up --build
```

Open http://localhost:8000

## Quick Start (Local)

```bash
# Terminal 1 — VA backend
cd VA && pip install -r requirements.txt
uvicorn api:app --host 0.0.0.0 --port 5789 --reload

# Terminal 2 — VB frontend
cd VB && npm install && npm run dev
```

## Vehicle A Assembly
- Potentiometer → A0
- Brake button → D2 (with pull-down resistor to GND)
- LED Green → D8 (via 220Ω resistor)
- LED Red → D9 (via 220Ω resistor)
- SoftwareSerial TX → D11
- SoftwareSerial RX → D10

## Vehicle B Assembly
- Alert LED → D7 (via 220Ω resistor)
- Buzzer → D6
- Motor DC → D5 (via NPN transistor: Base→D5, Collector→Motor–, Emitter→GND, Motor+→5V)
- SoftwareSerial RX → D10
- SoftwareSerial TX → D11
- GND shared between both Arduinos

## Components
| Component       | Qty | Function              |
|-----------------|-----|-----------------------|
| Arduino UNO     | 2   | Vehicle control       |
| Protoboard      | 2   | Electrical layout     |
| Potentiometer   | 2   | Speed simulation      |
| Push Button     | 1   | Brake simulation      |
| LED Green       | 1   | Normal operation      |
| LED Red         | 2   | Alert/braking         |
| Buzzer          | 1   | Audio alert           |
| DC Motor        | 1   | Vehicle movement      |
| NPN Transistor  | 1   | Motor control         |
| 220Ω Resistors  | 4   | LED protection        |
| Jumpers         | —   | Wiring                |
