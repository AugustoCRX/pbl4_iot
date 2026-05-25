import json
import os
import pytest
import asyncio
import tempfile

@pytest.fixture(autouse=True)
def reset_state(tmp_path):
    import utils.dispatcher as disp
    initial = {
        "vehicle_id": "VA", "speed": 0, "acceleration": 0,
        "motion_state": "stop",
        "emergency": {"state": False, "stop": False, "severity": "low"},
        "change_lane": {"state": False, "direction": None},
        "object_detection": {"state": False},
        "turn": {"direction": None}
    }
    state_file = tmp_path / "state.json"
    state_file.write_text(json.dumps(initial))
    original = disp.STATE_FILE
    disp.STATE_FILE = str(state_file)
    yield disp
    disp.STATE_FILE = original

@pytest.fixture(autouse=True)
def no_ws_broadcast(monkeypatch):
    from utils.dispatcher import dispatcher
    monkeypatch.setattr(dispatcher, "_manager", None)

@pytest.fixture(autouse=True)
def no_serial_logs(tmp_path, monkeypatch):
    import serial_worker as sw
    monkeypatch.setattr(sw, "VA_SERIAL_LOG", str(tmp_path / "va.log"))
    monkeypatch.setattr(sw, "VB_SERIAL_LOG", str(tmp_path / "vb.log"))

def run(coro):
    return asyncio.run(coro)

def test_accelerate_sets_acceleration(tmp_path, reset_state):
    from actions.accelerate import handle_accelerate
    run(handle_accelerate(10, log_dir=str(tmp_path)))
    state = reset_state.read_state()
    assert state["acceleration"] == 10
    assert state["motion_state"] == "accelerate"

def test_accelerate_no_serial(tmp_path, reset_state, monkeypatch):
    import serial_worker as sw
    sent = []
    monkeypatch.setattr(sw, "write_va_serial_log", lambda *a: sent.append(a))
    from actions.accelerate import handle_accelerate
    run(handle_accelerate(10, log_dir=str(tmp_path)))
    assert sent == []

def test_brake_sets_negative_acceleration(tmp_path, reset_state):
    reset_state.write_state({**reset_state.read_state(), "speed": 60, "acceleration": 10})
    from actions.brake import handle_brake
    run(handle_brake(10, log_dir=str(tmp_path)))
    state = reset_state.read_state()
    assert state["acceleration"] == -10

def test_brake_sends_serial(tmp_path, reset_state, monkeypatch):
    import serial_worker as sw
    sent = []
    monkeypatch.setattr(sw, "write_va_serial_log", lambda *a: sent.append(a))
    monkeypatch.setattr(sw, "write_vb_serial_log", lambda *a: None)
    reset_state.write_state({**reset_state.read_state(), "speed": 60})
    from actions.brake import handle_brake
    run(handle_brake(10, log_dir=str(tmp_path)))
    assert len(sent) == 1

def test_turn_updates_direction(tmp_path, reset_state):
    from actions.turn import handle_turn
    run(handle_turn("left", log_dir=str(tmp_path)))
    state = reset_state.read_state()
    assert state["turn"]["direction"] == "left"

def test_emergency_sets_state(tmp_path, reset_state):
    from actions.emergency import handle_emergency
    run(handle_emergency(True, False, "high", log_dir=str(tmp_path)))
    state = reset_state.read_state()
    assert state["emergency"]["state"] is True
    assert state["emergency"]["severity"] == "high"

def test_change_lane_sets_state(tmp_path, reset_state):
    from actions.change_lane import handle_change_lane
    run(handle_change_lane(True, "right", log_dir=str(tmp_path)))
    state = reset_state.read_state()
    assert state["change_lane"]["state"] is True
    assert state["change_lane"]["direction"] == "right"

def test_object_detection_sets_state(tmp_path, reset_state):
    from actions.object_detection import handle_object_detection
    run(handle_object_detection(True, distance=50, log_dir=str(tmp_path)))
    state = reset_state.read_state()
    assert state["object_detection"]["state"] is True
