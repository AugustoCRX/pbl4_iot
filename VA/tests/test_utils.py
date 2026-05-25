import time
import json
import os
import tempfile
import pytest
from unittest.mock import patch

def test_get_log_time_starts_at_zero():
    from utils.dispatcher import init_timer, get_log_time
    init_timer()
    result = get_log_time()
    assert result == "[00:00]"

def test_get_log_time_advances():
    from utils.dispatcher import init_timer, get_log_time
    with patch("utils.dispatcher.time") as mock_time:
        mock_time.time.return_value = 0.0
        init_timer()
        mock_time.time.return_value = 1.0  # 1 real second = 1 log minute
        result = get_log_time()
    assert result == "[00:01]"

def test_derive_motion_state_stop():
    from utils.dispatcher import derive_motion_state
    assert derive_motion_state(0, 0) == "stop"

def test_derive_motion_state_accelerate():
    from utils.dispatcher import derive_motion_state
    assert derive_motion_state(30, 10) == "accelerate"

def test_derive_motion_state_brake():
    from utils.dispatcher import derive_motion_state
    assert derive_motion_state(50, -10) == "brake"

def test_derive_motion_state_back_up():
    from utils.dispatcher import derive_motion_state
    assert derive_motion_state(-20, -10) == "back_up"

def test_derive_motion_state_starting_reverse():
    from utils.dispatcher import derive_motion_state
    assert derive_motion_state(0, -10) == "back_up"

def test_derive_motion_state_constant_speed():
    from utils.dispatcher import derive_motion_state
    assert derive_motion_state(60, 0) == "constant_speed"

def test_read_write_state(tmp_path):
    from utils.dispatcher import read_state, write_state
    import utils.dispatcher as disp
    state_file = tmp_path / "state.json"
    initial = {"vehicle_id": "VA", "speed": 0, "acceleration": 0}
    state_file.write_text(json.dumps(initial))
    original = disp.STATE_FILE
    disp.STATE_FILE = str(state_file)
    try:
        s = read_state()
        assert s["speed"] == 0
        s["speed"] = 50
        write_state(s)
        s2 = read_state()
        assert s2["speed"] == 50
    finally:
        disp.STATE_FILE = original

def test_encode_serial_returns_8_chars():
    from serial_worker import encode_serial
    code = encode_serial({"event": "brake", "speed": 50})
    assert len(code) == 8
    assert code == code.upper()

def test_encode_serial_is_deterministic():
    from serial_worker import encode_serial
    d = {"event": "brake", "speed": 50}
    assert encode_serial(d) == encode_serial(d)

def test_encode_serial_changes_with_data():
    from serial_worker import encode_serial
    assert encode_serial({"speed": 10}) != encode_serial({"speed": 20})

def test_write_serial_logs(tmp_path):
    import serial_worker as sw
    original_va = sw.VA_SERIAL_LOG
    original_vb = sw.VB_SERIAL_LOG
    sw.VA_SERIAL_LOG = str(tmp_path / "va_serial.log")
    sw.VB_SERIAL_LOG = str(tmp_path / "vb_serial.log")
    try:
        sw.write_va_serial_log("speed", "ABCD1234", "[00:05]")
        sw.write_vb_serial_log("speed", "ABCD1234", "[00:05]")
        va_content = open(sw.VA_SERIAL_LOG).read()
        vb_content = open(sw.VB_SERIAL_LOG).read()
        assert "SPEED INFORMATION SENT - SERIAL ABCD1234" in va_content
        assert "SPEED INFORMATION RECEIVE - SERIAL ABCD1234" in vb_content
    finally:
        sw.VA_SERIAL_LOG = original_va
        sw.VB_SERIAL_LOG = original_vb
