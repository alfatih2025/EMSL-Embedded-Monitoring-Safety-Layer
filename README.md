# EMSL

An extensible monitoring and diagnostics framework for microcontrollers and development boards.

## Phase 4 dashboard

The React and TypeScript dashboard implements the Phase 4 web interface. It includes:

- Overview, Memory, Processor, Diagnostics, Devices, Sessions, and Settings views
- Persistent simulated-data labeling
- Connected, stale, and disconnected states
- Capability-aware unsupported metric displays
- Recharts resource timeline
- JSON session export
- Desktop and mobile navigation
- Keyboard focus and reduced-motion behavior

The repository does not include a running gateway or live board fixture. The dashboard therefore starts in clearly labeled simulated mode until a gateway WebSocket contract is provided.

## Run

```bash
npm install
npm run dev -- --port 4173
```

Production build:

```bash
npm run build
npm run preview -- --port 4173
```

Verification:

```bash
npm test
npm run verify
npm run build
```

Design direction: `DESIGN_DIRECTION.md`
