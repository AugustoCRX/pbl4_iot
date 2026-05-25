import json
import os
import threading
import time

_start_time: float = time.time()
_state_lock = threading.Lock()
STATE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "state.json")


def init_timer():
    global _start_time
    _start_time = time.time()


def get_log_time() -> str:
    # 1 real second = 1 simulated log minute (fast demo mode)
    elapsed = int(time.time() - _start_time)
    hours = elapsed // 60
    minutes = elapsed % 60
    return f"[{hours:02d}:{minutes:02d}]"


def derive_motion_state(speed: int, acceleration: int) -> str:
    if speed == 0 and acceleration == 0:
        return "stop"
    if speed < 0 or (speed == 0 and acceleration < 0):
        return "back_up"
    if speed > 0 and acceleration < 0:
        return "brake"
    if acceleration > 0:
        return "accelerate"
    return "constant_speed"


def read_state() -> dict:
    with _state_lock:
        with open(STATE_FILE, "r") as f:
            return json.load(f)


def write_state(state: dict):
    with _state_lock:
        with open(STATE_FILE, "w") as f:
            json.dump(state, f, indent=2)


class Dispatcher:
    def __init__(self):
        self._manager = None

    def set_manager(self, manager):
        self._manager = manager

    async def dispatch(
        self,
        event_type: str,
        log_path: str,
        log_lines: list,
        event_data: dict,
        notify_vb: bool = False,
    ):
        from serial_worker import encode_serial, write_va_serial_log, write_vb_serial_log

        ts = get_log_time()
        os.makedirs(os.path.dirname(os.path.abspath(log_path)), exist_ok=True)

        with open(log_path, "a") as f:
            for line in log_lines:
                f.write(f"{ts}{line}\n")

        serial_code = None
        if notify_vb:
            serial_code = encode_serial(event_data)
            with open(log_path, "a") as f:
                f.write(f"{ts}ALERT: SEND NOTIFICATION TO VEHICLE B - SERIAL: {serial_code}\n")
            write_va_serial_log(event_type, serial_code, ts)
            write_vb_serial_log(event_type, serial_code, ts)

        if self._manager:
            ws_msg = {
                "event": event_type,
                "vehicle_id": event_data.get("vehicle_id", "VA"),
                "timestamp": ts,
                "data": event_data,
            }
            if serial_code:
                from serial_worker import VA_SERIAL_PORT, VB_SERIAL_PORT
                ws_msg["serial"] = serial_code
                ws_msg["va_port"] = VA_SERIAL_PORT
                ws_msg["vb_port"] = VB_SERIAL_PORT
            await self._manager.broadcast(ws_msg)


dispatcher = Dispatcher()
