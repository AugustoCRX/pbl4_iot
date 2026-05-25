export default function Serial({ entries }) {
  if (!entries || entries.length === 0) {
    return <div style={{ color: '#666', fontStyle: 'italic' }}>No serial activity yet.</div>
  }
  return (
    <div style={{ fontFamily: 'monospace', fontSize: '0.85rem' }}>
      {entries.map((e, i) => (
        <div key={i} style={{ color: e.direction === 'sent' ? '#88ff88' : '#88aaff', padding: '2px 0' }}>
          {e.ts} SERIAL {e.port} {e.type.toUpperCase()} INFORMATION {e.direction === 'sent' ? 'SENT' : 'RECEIVE'} — SERIAL {e.serial}
        </div>
      ))}
    </div>
  )
}
