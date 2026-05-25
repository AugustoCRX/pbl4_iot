import { describe, it, expect } from 'vitest'
import { render, screen } from '@testing-library/react'
import SpeedWarning from '../components/hud/speed_warning.jsx'
import ChangeLane from '../components/hud/change_lane.jsx'
import Emergency from '../components/hud/emergency.jsx'
import ObjectDetection from '../components/hud/object_detection.jsx'
import Serial from '../components/hud/serial.jsx'

describe('SpeedWarning', () => {
  it('shows Freiando when braking', () => {
    render(<SpeedWarning motionState="brake" speed={50} acceleration={-10} />)
    expect(screen.getByText(/Freiando/i)).toBeInTheDocument()
  })
  it('shows Acelerando when accelerating', () => {
    render(<SpeedWarning motionState="accelerate" speed={30} acceleration={10} />)
    expect(screen.getByText(/Acelerando/i)).toBeInTheDocument()
  })
  it('shows speed value', () => {
    render(<SpeedWarning motionState="constant_speed" speed={60} acceleration={0} />)
    expect(screen.getByText(/60/)).toBeInTheDocument()
  })
})

describe('ChangeLane', () => {
  it('renders nothing when state is false', () => {
    const { container } = render(<ChangeLane state={false} direction="right" />)
    expect(container.firstChild).toBeNull()
  })
  it('shows direction when active', () => {
    render(<ChangeLane state={true} direction="right" />)
    expect(screen.getByText(/RIGHT/i)).toBeInTheDocument()
  })
})

describe('Emergency', () => {
  it('renders nothing when no emergency', () => {
    const { container } = render(<Emergency state={false} stop={false} severity="low" />)
    expect(container.firstChild).toBeNull()
  })
  it('shows EMERGENCY when active', () => {
    render(<Emergency state={true} stop={false} severity="high" />)
    expect(screen.getByText(/EMERGENCY/i)).toBeInTheDocument()
  })
  it('shows STOP when emergency stop active', () => {
    render(<Emergency state={true} stop={true} severity="critical" />)
    expect(screen.getByText(/STOP/i)).toBeInTheDocument()
  })
})

describe('ObjectDetection', () => {
  it('renders nothing when no object', () => {
    const { container } = render(<ObjectDetection state={false} />)
    expect(container.firstChild).toBeNull()
  })
  it('shows alert when object detected', () => {
    render(<ObjectDetection state={true} />)
    expect(screen.getByText(/OBJECT DETECTED/i)).toBeInTheDocument()
  })
})

describe('Serial', () => {
  it('renders serial log entries with port name', () => {
    const entries = [
      { ts: '[00:01]', type: 'speed', direction: 'sent', serial: 'ABCD1234', port: 'COM4' }
    ]
    render(<Serial entries={entries} />)
    expect(screen.getByText(/ABCD1234/)).toBeInTheDocument()
    expect(screen.getByText(/COM4/)).toBeInTheDocument()
  })
  it('shows empty state message when no entries', () => {
    render(<Serial entries={[]} />)
    expect(screen.getByText(/No serial/i)).toBeInTheDocument()
  })
})
