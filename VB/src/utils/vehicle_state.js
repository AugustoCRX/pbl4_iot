export function getMotionState(speed, acceleration) {
  if (speed === 0 && acceleration === 0) return 'stop'
  if (speed < 0) return 'back_up'
  if (speed > 0 && acceleration < 0) return 'brake'
  if (acceleration > 0) return 'accelerate'
  return 'constant_speed'
}

export function getMotionLabel(motionState) {
  const labels = {
    stop: 'Parado',
    accelerate: 'Acelerando',
    brake: 'Freiando',
    back_up: 'Dando Ré',
    constant_speed: 'Velocidade Constante',
  }
  return labels[motionState] ?? motionState
}
