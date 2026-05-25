export default function ChangeLane({ state, direction }) {
  if (!state) return null
  return (
    <div style={{ color: '#88aaff', padding: '4px 0' }}>
      <strong>[LANE CHANGE]</strong> {direction?.toUpperCase()} ←→
    </div>
  )
}
