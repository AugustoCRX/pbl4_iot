# Vehicle B — Frontend Documentation

React/Vite app at port 8000.

## Development
```bash
npm install
npm run dev       # http://localhost:8000
npm test          # Vitest unit tests
npm run build     # Production build
```

## Layout
- **Vehicle A Panel** (left): Input controls that POST to VA API
- **Vehicle B Panel** (right): Real-time status from WebSocket events
- **Serial Monitor** (bottom): Live V2V serial exchange

## WebSocket
Connects to `VITE_WS_URL` (default: `ws://localhost:5789/ws`).
Events update the Vehicle B panel and Serial Monitor automatically.

## Environment Variables
| Variable         | Default                      | Purpose               |
|------------------|------------------------------|-----------------------|
| VITE_WS_URL      | ws://localhost:5789/ws       | WebSocket endpoint    |
| VITE_API_URL     | http://localhost:5789        | REST API base URL     |
