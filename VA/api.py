import asyncio
import os
from contextlib import asynccontextmanager

from dotenv import load_dotenv
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), "..", ".env"))

from utils.dispatcher import (
    dispatcher, init_timer, read_state, write_state,
    derive_motion_state, get_log_time
)
from websocket import manager
from serial_worker import clear_serial_logs, log_break, open_serial_ports, close_serial_ports


LOG_DIR = "log/events"
_speed_task: asyncio.Task = None


def _clear_event_logs():
    os.makedirs(LOG_DIR, exist_ok=True)
    for name in ("speed.log", "turn.log", "emergency.log", "object_detection.log"):
        with open(os.path.join(LOG_DIR, name), "w") as f:
            f.write("")


def _init_state():
    state = read_state()
    state["speed"] = 0
    state["acceleration"] = 0
    state["motion_state"] = "stop"
    write_state(state)


async def _speed_update_loop():
    while True:
        await asyncio.sleep(1)
        state = read_state()
        accel = state.get("acceleration", 0)
        if accel == 0:
            continue
        new_speed = state["speed"] + accel
        state["speed"] = new_speed
        state["motion_state"] = derive_motion_state(new_speed, accel)
        write_state(state)
        ts = get_log_time()
        if accel >= 0:
            accel_str = f"ACELERATION: {accel} KM/H PER SECOND"
        else:
            accel_str = f"ACELERATION - {abs(accel)} KM/H PER SECOND"
        log_lines = ["VEICULO A", f"SPEED: {new_speed} KM/H", accel_str]
        notify = accel < 0
        await dispatcher.dispatch("speed", f"{LOG_DIR}/speed.log", log_lines, state, notify_vb=notify)


@asynccontextmanager
async def lifespan(app: FastAPI):
    global _speed_task
    init_timer()
    _clear_event_logs()
    clear_serial_logs()
    open_serial_ports()
    _init_state()
    dispatcher.set_manager(manager)
    _speed_task = asyncio.create_task(_speed_update_loop())
    yield
    if _speed_task:
        _speed_task.cancel()
    close_serial_ports()
    log_break(get_log_time())


app = FastAPI(lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# --- Pydantic models ---

class AccelerateBody(BaseModel):
    acceleration: int
    log_dir: str = LOG_DIR

class BrakeBody(BaseModel):
    amount: int
    log_dir: str = LOG_DIR

class TurnBody(BaseModel):
    direction: str
    log_dir: str = LOG_DIR

class EmergencyBody(BaseModel):
    state: bool
    stop: bool
    severity: str
    log_dir: str = LOG_DIR

class ChangeLaneBody(BaseModel):
    state: bool
    direction: str
    log_dir: str = LOG_DIR

class ObjectDetectionBody(BaseModel):
    state: bool
    distance: int = 0
    log_dir: str = LOG_DIR


# --- Endpoints ---

@app.get("/state")
def get_state():
    return read_state()


@app.post("/accelerate")
async def accelerate(body: AccelerateBody):
    from actions.accelerate import handle_accelerate
    return await handle_accelerate(body.acceleration, log_dir=body.log_dir)


@app.post("/brake")
async def brake(body: BrakeBody):
    from actions.brake import handle_brake
    return await handle_brake(body.amount, log_dir=body.log_dir)


@app.post("/turn")
async def turn(body: TurnBody):
    from actions.turn import handle_turn
    return await handle_turn(body.direction, log_dir=body.log_dir)


@app.post("/emergency")
async def emergency(body: EmergencyBody):
    from actions.emergency import handle_emergency
    return await handle_emergency(body.state, body.stop, body.severity, log_dir=body.log_dir)


@app.post("/change_lane")
async def change_lane(body: ChangeLaneBody):
    from actions.change_lane import handle_change_lane
    return await handle_change_lane(body.state, body.direction, log_dir=body.log_dir)


@app.post("/object_detection")
async def object_detection(body: ObjectDetectionBody):
    from actions.object_detection import handle_object_detection
    return await handle_object_detection(body.state, body.distance, log_dir=body.log_dir)


@app.websocket("/ws")
async def ws_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)
