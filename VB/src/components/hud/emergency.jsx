export default function Emergency({ state, stop, severity }) {
  if (!state) return null
  return (
    <div style={{ color: '#ff2222', padding: '4px 0', fontWeight: 'bold' }}>
      <strong>[EMERGENCY]</strong> {severity?.toUpperCase()}
      {stop && <span> — STOP!</span>}
    </div>
  )
}
