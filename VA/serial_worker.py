import hashlib
import json
import os
import threading

try:
    import serial
    _PYSERIAL = True
except ImportError:
    _PYSERIAL = False

VA_SERIAL_LOG = "log/serial/serial.log"
VB_SERIAL_LOG = os.getenv("VB_SERIAL_LOG_PATH", "../VB/src/log/serial.log")
VA_SERIAL_PORT = os.getenv("VA_SERIAL_PORT", "COM4")
VB_SERIAL_PORT = os.getenv("VB_SERIAL_PORT", "COM6")
SERIAL_BAUD_RATE = int(os.getenv("SERIAL_BAUD_RATE", "9600"))

_va_port = None
_vb_port = None
_port_lock = threading.Lock()


def open_serial_ports():
    """Open VA and VB serial ports. Silently skips unavailable ports."""
    global _va_port, _vb_port
    if not _PYSERIAL:
        return
    with _port_lock:
        for varname, port_name in (("_va_port", VA_SERIAL_PORT), ("_vb_port", VB_SERIAL_PORT)):
            try:
                p = serial.Serial(port_name, SERIAL_BAUD_RATE, timeout=1)
                globals()[varname] = p
            except serial.SerialException:
                globals()[varname] = None


def close_serial_ports():
    """Close open serial ports."""
    global _va_port, _vb_port
    with _port_lock:
        for port in (_va_port, _vb_port):
            if port and port.is_open:
                try:
                    port.close()
                except Exception:
                    pass
        _va_port = None
        _vb_port = None


def _write_port(port, data: str):
    if port and port.is_open:
        try:
            port.write(data.encode("utf-8"))
        except Exception:
            pass


def encode_serial(event_data: dict) -> str:
    serialized = json.dumps(event_data, sort_keys=True)
    return hashlib.md5(serialized.encode()).hexdigest()[:8].upper()


def _ensure_dir(path: str):
    d = os.path.dirname(os.path.abspath(path))
    os.makedirs(d, exist_ok=True)


def write_va_serial_log(event_type: str, serial_code: str, ts: str):
    _write_port(_va_port, f"{serial_code}\n")
    _ensure_dir(VA_SERIAL_LOG)
    with open(VA_SERIAL_LOG, "a") as f:
        f.write(f"{ts} SERIAL {VA_SERIAL_PORT} {event_type.upper()} INFORMATION SENT - SERIAL {serial_code}\n")


def write_vb_serial_log(event_type: str, serial_code: str, ts: str):
    _write_port(_vb_port, f"{serial_code}\n")
    _ensure_dir(VB_SERIAL_LOG)
    with open(VB_SERIAL_LOG, "a") as f:
        f.write(f"{ts} SERIAL {VB_SERIAL_PORT} {event_type.upper()} INFORMATION RECEIVE - SERIAL {serial_code}\n")


def clear_serial_logs():
    for path in [VA_SERIAL_LOG, VB_SERIAL_LOG]:
        _ensure_dir(path)
        with open(path, "w") as f:
            f.write("")


def log_break(ts: str):
    for path in [VA_SERIAL_LOG, VB_SERIAL_LOG]:
        _ensure_dir(path)
        with open(path, "a") as f:
            f.write(f"{ts} [BREAK]\n")
