import { describe, it, expect, vi, beforeEach } from 'vitest'
import { render, screen, fireEvent } from '@testing-library/react'

// Mock WebSocket
class MockWebSocket {
  constructor() { this.onmessage = null; this.onopen = null; this.onclose = null }
  send() {}
  close() {}
}
vi.stubGlobal('WebSocket', MockWebSocket)

// Mock fetch
global.fetch = vi.fn(() => Promise.resolve({ ok: true, json: () => Promise.resolve({}) }))

import App from '../App.jsx'

describe('App', () => {
  beforeEach(() => { vi.clearAllMocks() })

  it('renders Vehicle A and Vehicle B panels', () => {
    render(<App />)
    expect(screen.getByText(/Vehicle A/i)).toBeInTheDocument()
    expect(screen.getByText(/Vehicle B/i)).toBeInTheDocument()
  })

  it('renders acceleration input and confirm button', () => {
    render(<App />)
    expect(screen.getByLabelText(/Acceleration/i)).toBeInTheDocument()
    expect(screen.getByText(/Alterar Aceleração/i)).toBeInTheDocument()
  })

  it('renders brake button', () => {
    render(<App />)
    expect(screen.getByText(/Brake/i)).toBeInTheDocument()
  })

  it('shows motion state Parado by default on VB panel', () => {
    render(<App />)
    expect(screen.getAllByText(/Parado/i).length).toBeGreaterThan(0)
  })
})
