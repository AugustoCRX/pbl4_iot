# Vehicle A API Documentation

Base URL: `http://localhost:5789`

## Endpoints

### GET /state
Returns full vehicle state.

### POST /accelerate
Body: `{"acceleration": 10}`
Sets acceleration rate (km/h per second). Positive = speed up.

### POST /brake
Body: `{"amount": 10}`
Applies braking. Sets acceleration to -amount. Notifies Vehicle B.

### POST /turn
Body: `{"direction": "left" | "right"}`
Signals turn direction. Notifies Vehicle B.

### POST /emergency
Body: `{"state": true, "stop": false, "severity": "high"}`
Sets emergency state. Notifies Vehicle B.
Severity: low | medium | high | critical

### POST /change_lane
Body: `{"state": true, "direction": "right"}`
Sets lane change state. Notifies Vehicle B.

### POST /object_detection
Body: `{"state": true, "distance": 30}`
Sets dangerous object detected. Notifies Vehicle B.

### WebSocket ws://localhost:5789/ws
Receives real-time JSON events when state changes.

## Log Files
- `log/events/speed.log` — speed/acceleration events
- `log/events/turn.log` — turn and lane change events
- `log/events/emergency.log` — emergency events
- `log/events/object_detection.log` — object detection events
- `log/serial/serial.log` — serial transmissions sent by VA
