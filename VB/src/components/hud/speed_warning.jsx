import { getMotionLabel } from '../../utils/vehicle_state.js'

export default function SpeedWarning({ motionState, speed, acceleration }) {
  const label = getMotionLabel(motionState)
  const color = motionState === 'brake' ? '#ff4444'
    : motionState === 'accelerate' ? '#44ff88'
    : motionState === 'back_up' ? '#ffaa00'
    : '#e0e0e0'

  return (
    <div style={{ color, padding: '4px 0' }}>
      <strong>[SPEED]</strong> {label} — {speed} KM/H
      {acceleration !== 0 && (
        <span> | ACCEL: {acceleration} KM/H/s</span>
      )}
    </div>
  )
}
