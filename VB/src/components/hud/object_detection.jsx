export default function ObjectDetection({ state }) {
  if (!state) return null
  return (
    <div style={{ color: '#ffcc00', padding: '4px 0' }}>
      <strong>[OBJECT DETECTED]</strong> Dangerous object ahead
    </div>
  )
}
