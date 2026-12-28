# Phase 4 — Web Dashboard & Live Visualization

**Primary agent:** GitHub Copilot for UI implementation  
**Architecture/integration owner:** Codex

## Objective
Build the complete responsive web interface with live device telemetry, using the “Field Instrument / Living Lab” art direction in `DESIGN_DIRECTION.md`.

## Pages
- Overview.
- Memory.
- Processor.
- Diagnostics (initially informational, full rules arrive in Phase 5).
- Devices / Sessions.
- Settings.

## Prompt for Codex
Prepare the dashboard application integration contract: typed API client, WebSocket event types, route skeleton, shared domain types, and test fixtures. Ensure frontend types mirror the canonical protocol without weakening validation. Do not generate a generic dashboard design. Review `DESIGN_DIRECTION.md` and create a component inventory and page-level data contracts before implementation.

## Prompt for GitHub Copilot
Implement the EMSL dashboard as a polished, responsive React + TypeScript application following `DESIGN_DIRECTION.md` exactly. The visual concept is “Field Instrument / Living Lab”: warm paper canvas, botanical greens, moss, citrus highlight, clay warning, editorial serif headings, readable sans-serif UI, generous whitespace, and varied editorial layouts.

Avoid the default dark navy/electric-blue/purple SaaS look, neon, glassmorphism, generic grid of identical cards, excessive rounded cards, and decorative 3D. Make the dashboard feel like a carefully designed scientific field notebook.

Build:
1. Persistent device selector and connection status.
2. Overview page with device identity, memory condition narrative, resource timeline, compact CPU strip, field notes, and recent events.
3. Memory page with distinct physical RAM, heap, stack, flash, and PSRAM regions only when supported.
4. Processor page separating clock frequency, core count, utilization, and task metrics. Unsupported values must be explained, not replaced with zero.
5. Diagnostics page with evidence and confidence placeholders.
6. Devices/sessions page with connect, disconnect, session list, and export.
7. Settings for sampling display preferences and theme/accessibility options if in scope.

UX requirements:
- Live updates over WebSocket with reconnect and stale-data indicators.
- Loading, empty, disconnected, stale, error, unsupported, and demo states.
- Persistent “SIMULATED DATA” badge for simulator sessions.
- Correct units and tooltips for every metric.
- Keyboard focus, accessible contrast, reduced motion, and mobile layouts.
- Charts with hover/focus tooltips, time range selection, event markers, and readable axes.
- Use realistic fixture data only in explicit demo mode.
- No invented CPU utilization or memory metrics.

Use a chart library selected in the ADR. Add component tests for metric states, stale connection, and simulated sessions. Include screenshot review at desktop and mobile widths. Refine visual hierarchy rather than adding more cards.

## Acceptance criteria
- [ ] All main pages render and navigate.
- [ ] Live WebSocket data updates correctly.
- [ ] Disconnected/stale/unsupported/demo states are unmistakable.
- [ ] Dashboard follows the specified visual direction.
- [ ] Desktop and mobile layouts are usable.
- [ ] Charts label units and time ranges.
- [ ] Accessibility and component tests pass.
