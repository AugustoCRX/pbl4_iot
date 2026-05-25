import { useState, useEffect, useRef, useCallback } from 'react'
import './App.css'
import { getMotionState, getMotionLabel } from './utils/vehicle_state.js'
import SpeedWarning from './components/hud/speed_warning.jsx'
import ChangeLane from './components/hud/change_lane.jsx'
import Emergency from './components/hud/emergency.jsx'
import ObjectDetection from './components/hud/object_detection.jsx'
import Serial from './components/hud/serial.jsx'

const API = import.meta.env.VITE_API_URL || 'http://localhost:5789'
const WS_URL = import.meta.env.VITE_WS_URL || 'ws://localhost:5789/ws'

const INITIAL_STATE = {
  speed: 0, acceleration: 0, motion_state: 'stop',
  emergency: { state: false, stop: false, severity: 'low' },
  change_lane: { state: false, direction: null },
  object_detection: { state: false },
  turn: { direction: null },
}

export default function App() {
  const [vaState, setVaState] = useState(INITIAL_STATE)
  const [vbState, setVbState] = useState(INITIAL_STATE)
  const [serialEntries, setSerialEntries] = useState([])
  const [accelInput, setAccelInput] = useState(10)
  const [brakeAmount, setBrakeAmount] = useState(10)
  const [emergencyOn, setEmergencyOn] = useState(false)
  const [changeLaneOn, setChangeLaneOn] = useState(false)
  const [objDetectOn, setObjDetectOn] = useState(false)
  const wsRef = useRef(null)

  useEffect(() => {
    const ws = new WebSocket(WS_URL)
    wsRef.current = ws
    ws.onmessage = (e) => {
      const msg = JSON.parse(e.data)
      setVbState(prev => {
        const next = { ...prev, ...msg.data }
        if (msg.data?.emergency) next.emergency = { ...prev.emergency, ...msg.data.emergency }
        if (msg.data?.change_lane) next.change_lane = { ...prev.change_lane, ...msg.data.change_lane }
        if (msg.data?.object_detection) next.object_detection = { ...prev.object_detection, ...msg.data.object_detection }
        return next
      })
      if (msg.serial) {
        setSerialEntries(prev => [...prev.slice(-49), {
          ts: msg.timestamp,
          type: msg.event,
          direction: 'sent',
          serial: msg.serial,
          port: msg.va_port || 'COM?',
        }, {
          ts: msg.timestamp,
          type: msg.event,
          direction: 'receive',
          serial: msg.serial,
          port: msg.vb_port || 'COM?',
        }])
      }
    }
    return () => ws.close()
  }, [])

  const post = useCallback(async (path, body) => {
    const res = await fetch(`${API}${path}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
    })
    if (res.ok) {
      const data = await res.json()
      setVaState(prev => ({ ...prev, ...data }))
    }
  }, [])

  const handleConfirmAccel = () => post('/accelerate', { acceleration: Number(accelInput) })
  const handleBrake = () => post('/brake', { amount: Number(brakeAmount) })
  const handleTurn = (dir) => post('/turn', { direction: dir })
  const handleEmergency = () => {
    const next = !emergencyOn
    setEmergencyOn(next)
    post('/emergency', { state: next, stop: false, severity: next ? 'high' : 'low' })
  }
  const handleChangeLane = (dir) => {
    const next = !changeLaneOn
    setChangeLaneOn(next)
    post('/change_lane', { state: next, direction: dir })
  }
  const handleObjDetect = () => {
    const next = !objDetectOn
    setObjDetectOn(next)
    post('/object_detection', { state: next, distance: 30 })
  }

  const vaMotion = getMotionState(vaState.speed, vaState.acceleration)
  const vbMotion = getMotionState(vbState.speed, vbState.acceleration)

  return (
    <div className="app">
      <h1 className="app-title">[ V2V VEHICLE COMMUNICATION MONITOR ]</h1>
      <div className="panels">
        {/* Vehicle A Panel */}
        <div className="panel">
          <div className="panel-title">VEHICLE A — TRANSMITTER</div>
          <div className="status-value">{getMotionLabel(vaMotion)}</div>
          <div style={{ margin: '8px 0', color: '#aaa' }}>
            Speed: {vaState.speed} KM/H | Accel: {vaState.acceleration} KM/H/s
          </div>
          <div className="field">
            <label htmlFor="accel-input">Acceleration (KM/H/s)</label>
            <input
              id="accel-input"
              type="number"
              value={accelInput}
              onChange={e => setAccelInput(e.target.value)}
            />
            <button className="btn" style={{ marginLeft: 8 }} onClick={handleConfirmAccel}>
              Alterar Aceleração
            </button>
          </div>
          <div className="field">
            <label htmlFor="brake-input">Deceleration Amount (KM/H)</label>
            <input
              id="brake-input"
              type="number"
              value={brakeAmount}
              onChange={e => setBrakeAmount(e.target.value)}
            />
            <button className="btn btn-danger" style={{ marginLeft: 8 }} onClick={handleBrake}>
              Brake
            </button>
          </div>
          <div>
            <button className="btn" onClick={() => handleTurn('left')}>Turn Left</button>
            <button className="btn" onClick={() => handleTurn('right')}>Turn Right</button>
          </div>
          <div style={{ marginTop: 8 }}>
            <button className="btn" onClick={() => handleChangeLane('left')}>
              {changeLaneOn ? 'Lane Left' : 'Lane Left'}
            </button>
            <button className="btn" onClick={() => handleChangeLane('right')}>
              {changeLaneOn ? 'Lane Right' : 'Lane Right'}
            </button>
            <button className={`btn ${emergencyOn ? 'btn-danger' : 'btn-warning'}`} onClick={handleEmergency}>
              {emergencyOn ? 'EMERGENCY ON' : 'Emergency'}
            </button>
            <button className={`btn ${objDetectOn ? 'btn-danger' : ''}`} onClick={handleObjDetect}>
              {objDetectOn ? 'OBJ DETECT ON' : 'Obj Detect'}
            </button>
          </div>
        </div>

        {/* Vehicle B Panel */}
        <div className="panel">
          <div className="panel-title">VEHICLE B — RECEIVER</div>
          <div className="status-value">{getMotionLabel(vbMotion)}</div>
          <div style={{ margin: '8px 0', color: '#aaa' }}>
            Speed: {vbState.speed} KM/H | Accel: {vbState.acceleration} KM/H/s
          </div>
          <div className="hud">
            <SpeedWarning
              motionState={vbMotion}
              speed={vbState.speed}
              acceleration={vbState.acceleration}
            />
            <ChangeLane
              state={vbState.change_lane?.state}
              direction={vbState.change_lane?.direction}
            />
            <Emergency
              state={vbState.emergency?.state}
              stop={vbState.emergency?.stop}
              severity={vbState.emergency?.severity}
            />
            <ObjectDetection state={vbState.object_detection?.state} />
          </div>
        </div>
      </div>

      {/* Serial Monitor */}
      <div className="serial-panel">
        <div className="serial-title">[ SERIAL MONITOR — V2V CHANNEL ]</div>
        <Serial entries={serialEntries} />
      </div>
    </div>
  )
}
