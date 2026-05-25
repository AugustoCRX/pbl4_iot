import { describe, it, expect } from 'vitest'
import { getMotionState, getMotionLabel } from '../utils/vehicle_state.js'

describe('getMotionState', () => {
  it('returns stop when speed 0 and accel 0', () => {
    expect(getMotionState(0, 0)).toBe('stop')
  })
  it('returns accelerate when speed > 0 and accel > 0', () => {
    expect(getMotionState(30, 10)).toBe('accelerate')
  })
  it('returns brake when speed > 0 and accel < 0', () => {
    expect(getMotionState(50, -10)).toBe('brake')
  })
  it('returns back_up when speed < 0', () => {
    expect(getMotionState(-20, -5)).toBe('back_up')
  })
  it('returns constant_speed when accel 0 and speed != 0', () => {
    expect(getMotionState(60, 0)).toBe('constant_speed')
  })
})

describe('getMotionLabel', () => {
  it('maps stop correctly', () => {
    expect(getMotionLabel('stop')).toBe('Parado')
  })
  it('maps accelerate correctly', () => {
    expect(getMotionLabel('accelerate')).toBe('Acelerando')
  })
  it('maps brake correctly', () => {
    expect(getMotionLabel('brake')).toBe('Freiando')
  })
  it('maps back_up correctly', () => {
    expect(getMotionLabel('back_up')).toBe('Dando Ré')
  })
  it('maps constant_speed correctly', () => {
    expect(getMotionLabel('constant_speed')).toBe('Velocidade Constante')
  })
})
