import json
import pytest
from fastapi.testclient import TestClient

@pytest.fixture
def client(tmp_path, monkeypatch):
    import utils.dispatcher as disp
    import serial_worker as sw

    initial = {
        "vehicle_id": "VA", "speed": 0, "acceleration": 0,
        "motion_state": "stop",
        "emergency": {"state": False, "stop": False, "severity": "low"},
        "change_lane": {"state": False, "direction": None},
        "object_detection": {"state": False},
        "turn": {"direction": None}
    }
    (tmp_path / "state.json").write_text(json.dumps(initial))
    monkeypatch.setattr(disp, "STATE_FILE", str(tmp_path / "state.json"))
    monkeypatch.setattr(sw, "VA_SERIAL_LOG", str(tmp_path / "va.log"))
    monkeypatch.setattr(sw, "VB_SERIAL_LOG", str(tmp_path / "vb.log"))
    monkeypatch.setattr(disp.dispatcher, "_manager", None)

    from api import app
    return TestClient(app)

def test_get_state(client):
    res = client.get("/state")
    assert res.status_code == 200
    assert res.json()["vehicle_id"] == "VA"

def test_accelerate_endpoint(client, tmp_path):
    res = client.post("/accelerate", json={"acceleration": 10, "log_dir": str(tmp_path)})
    assert res.status_code == 200
    assert res.json()["acceleration"] == 10

def test_brake_endpoint(client, tmp_path):
    res = client.post("/brake", json={"amount": 10, "log_dir": str(tmp_path)})
    assert res.status_code == 200
    assert res.json()["acceleration"] == -10

def test_turn_endpoint(client, tmp_path):
    res = client.post("/turn", json={"direction": "left", "log_dir": str(tmp_path)})
    assert res.status_code == 200

def test_emergency_endpoint(client, tmp_path):
    res = client.post("/emergency", json={
        "state": True, "stop": False, "severity": "high", "log_dir": str(tmp_path)
    })
    assert res.status_code == 200

def test_change_lane_endpoint(client, tmp_path):
    res = client.post("/change_lane", json={
        "state": True, "direction": "right", "log_dir": str(tmp_path)
    })
    assert res.status_code == 200

def test_object_detection_endpoint(client, tmp_path):
    res = client.post("/object_detection", json={
        "state": True, "distance": 30, "log_dir": str(tmp_path)
    })
    assert res.status_code == 200
