# Phase 3 — EMSL Gateway & USB Serial Transport

**Primary agent:** Codex  
**Supporting agent:** GitHub Copilot for parser hardening and tests

## Objective
Build a local host gateway that connects to the ESP32 serial port, validates frames, normalizes telemetry, and streams updates to the dashboard.

## Scope
- Serial port selection and connection lifecycle.
- Protocol parser and validator.
- Device sessions and sequence tracking.
- WebSocket event stream.
- Local persistence for MVP.
- Reconnect and stale-data behavior.
- No remote device control or firmware flashing.

## Prompt for Codex
Implement the EMSL local gateway according to the PRD and Phase 1 protocol contract. Use the gateway language selected in the ADR. Build a clean separation between serial transport, protocol parsing, normalization, session management, persistence, and WebSocket API.

Requirements:
1. List available serial ports and allow explicit selection.
2. Connect/disconnect cleanly and release the port on shutdown.
3. Parse bounded newline-delimited frames; reject malformed, oversized, invalid-version, and invalid-range messages safely.
4. Validate every frame against protocol v1.
5. Track device identity, session ID, sequence gaps, uptime resets, reconnects, and gateway receive time.
6. Normalize units without changing the meaning of metrics.
7. Preserve capability states and null values.
8. Broadcast normalized events to WebSocket clients.
9. Provide a local REST endpoint for health, ports, devices, and session history.
10. Store session samples locally using SQLite or the selected persistence choice.
11. Mark data stale after a configurable timeout and disconnected after transport loss.
12. Keep local binding to loopback by default. Do not add remote command execution or firmware flashing.

Provide a simulator that emits valid ESP32 protocol fixtures so gateway development does not require hardware. Keep simulated data visibly labeled and isolated from live sessions. Add parser fuzz/negative tests, reconnect tests, sequence-gap tests, and tests for unsupported metrics.

## Prompt for GitHub Copilot
Audit gateway code for serial lifecycle leaks, race conditions, malformed input handling, stale data bugs, WebSocket reconnection behavior, and database schema issues. Add targeted tests and improve error messages. Do not add remote-control functionality.

## Acceptance criteria
- [ ] Gateway starts locally and reports health.
- [ ] Serial ports can be listed and selected.
- [ ] Valid telemetry is normalized and broadcast.
- [ ] Invalid/oversized frames are rejected safely.
- [ ] Reconnect, reset, stale, and disconnect states work.
- [ ] Simulator is clearly labeled.
- [ ] Session samples persist and can be exported.
- [ ] Localhost-only default is enforced.
