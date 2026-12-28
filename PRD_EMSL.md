# Product Requirements Document (PRD)
# EMSL — Embedded Monitoring & Safety Layer

**Version:** 0.1.0  
**Status:** Draft for implementation  
**Product type:** Open-source developer tool / embedded diagnostics framework  
**Primary interface:** Web dashboard + local gateway + embedded firmware agents

---

## 1. Product summary

EMSL is a modular framework for monitoring and diagnosing microcontroller development boards through a unified web dashboard. A small firmware-side agent collects platform-supported telemetry; a host-side gateway discovers or connects to devices, validates and normalizes telemetry, and streams it to the dashboard.

EMSL focuses on:
1. Memory observability (SRAM/heap/stack/PSRAM/flash where measurable).
2. Processor and runtime observability (clock, cores, task metrics, utilization only where valid).
3. Diagnostic insights based on evidence and platform capabilities.
4. A common adapter model for multiple MCU families.
5. Low firmware overhead and transparent measurement limitations.

EMSL may include optional Rust modules or Rust-based components to improve type safety and reduce certain classes of memory-safety errors. Rust does not automatically make C/C++ code safe and does not eliminate memory exhaustion, fragmentation, or bugs at FFI boundaries.

## 2. Problem statement

Embedded developers often lack a single, understandable view of runtime resource behavior across different boards. Tooling is fragmented by vendor, framework, transport, and MCU family. Metrics differ across platforms, and a dashboard that assumes every board exposes identical information can mislead users.

Developers need a lightweight and extensible way to:
- inspect memory and processor telemetry;
- observe resource trends over time;
- notice suspicious patterns early;
- compare supported metrics across boards;
- diagnose without adding excessive overhead to constrained firmware.

## 3. Product vision

**One dashboard. Multiple microcontrollers. Honest, actionable diagnostics.**

EMSL should feel like a field instrument for embedded developers: reliable, transparent, modular, and easy to understand.

## 4. Goals

### 4.1 MVP goals
- Connect to one supported ESP32 board over USB serial.
- Connect to Arduino Uno R3 over USB serial with a deliberately smaller metric set.
- Define a versioned, transport-independent telemetry schema.
- Show device identity, connection status, memory metrics, and supported CPU/runtime metrics.
- Stream telemetry to a responsive web dashboard.
- Store session history locally.
- Display unsupported metrics honestly.
- Provide basic trend-based diagnostics and clear caveats.
- Keep firmware overhead configurable and measured.

### 4.2 Later goals
- Add Wi-Fi/MQTT transport.
- Add Rust firmware or library integration where supported.
- Add more MCU adapters (RP2040, STM32, ESP8266, more ESP32 variants).
- Add allocation tracing or deeper diagnostics only where platform facilities support it.
- Add project/session export and comparison.

## 5. Non-goals

- Automatically repair arbitrary memory corruption.
- Guarantee zero memory leaks.
- Provide a universal CPU utilization metric for every MCU.
- Replace vendor debuggers, JTAG, hardware trace, or RTOS tools.
- Claim complete compatibility with every development board.
- Require cloud accounts or internet access for basic local monitoring.
- Add a heavyweight agent or large telemetry buffers to tiny MCUs.

## 6. Users and use cases

### Primary users
- Students and hobbyists learning embedded systems.
- Firmware developers debugging RAM and runtime issues.
- IoT developers validating long-running devices.
- Educators demonstrating memory, stack, heap, and CPU concepts.

### Core user stories
1. As a developer, I can connect a supported board over USB and see its identity and live telemetry.
2. As a developer, I can distinguish total physical RAM from free heap and stack measurements.
3. As a developer, I can see whether a metric is supported, unavailable, stale, or simulated.
4. As a developer, I can observe resource trends and correlate them with reset/reconnect events.
5. As a developer, I can export a monitoring session for debugging.
6. As a developer, I can add a new board adapter without rewriting the dashboard.
7. As a developer, I can disable optional telemetry to reduce firmware overhead.

## 7. Product architecture

```text
┌──────────────────────┐
│      Web UI          │ React / TypeScript
│ Overview / Memory    │
│ CPU / Diagnostics    │
└──────────┬───────────┘
           │ WebSocket / HTTP
┌──────────▼───────────┐
│   EMSL Gateway       │ Host process
│ Device sessions      │
│ Protocol validation  │
│ Normalization        │
│ Local persistence    │
└──────────┬───────────┘
           │ Serial / MQTT / TCP (later)
┌──────────▼───────────┐
│ Firmware Agent       │ Small C/C++ or Rust module
│ Platform adapter     │
│ Capability manifest  │
│ Telemetry sampler    │
└──────────┬───────────┘
           │
┌──────────▼───────────┐
│ MCU / Development    │ ESP32, AVR, RP2040, STM32...
│ Board                │
└──────────────────────┘
```

### Architectural boundaries
- **Firmware agent:** collects only metrics that the platform can reliably expose.
- **Adapter:** maps platform APIs to canonical EMSL metric fields.
- **Protocol:** transports versioned telemetry frames.
- **Gateway:** handles device I/O, validation, normalization, buffering, sessions, and persistence.
- **Dashboard:** renders normalized data and diagnostics; it does not make up hardware capabilities.
- **Diagnostics engine:** evaluates trends and rules with evidence and confidence.

## 8. Platform support model

Each adapter must declare capabilities. Use three broad support states:
- `supported`: valid measurement is available.
- `unsupported`: platform/adapter cannot provide it.
- `unavailable`: metric exists but cannot currently be read.
- `disabled`: capability exists but user/configuration disabled it.

Initial target matrix:

| Target | Initial transport | Memory | CPU/runtime |
|---|---|---|---|
| ESP32 classic | USB serial | Free heap, minimum free heap, largest free block; other regions if supported | Clock, cores; utilization/task metrics only if measured |
| Arduino Uno R3 | USB serial | SRAM estimates/free SRAM method, flash metadata if build-known | Clock and MCU identity; utilization generally unsupported in MVP |
| RP2040 | Later | Adapter-specific | Adapter-specific |
| STM32 | Later | Adapter-specific | Adapter-specific |
| ESP8266 | Later | Adapter-specific | Adapter-specific |

Do not equate:
- physical SRAM with free heap;
- flash capacity with RAM;
- CPU frequency with CPU utilization;
- total free heap with largest contiguous allocation;
- a falling free-heap trend with a proven leak.

## 9. Telemetry data model

Use a versioned canonical envelope. Suggested conceptual schema:

```json
{
  "protocol_version": "1.0",
  "device_id": "stable-device-id",
  "session_id": "session-id",
  "sequence": 42,
  "uptime_ms": 123456,
  "timestamp_ms": 0,
  "platform": {
    "vendor": "Espressif",
    "mcu": "ESP32",
    "board": "ESP32 DevKit V1",
    "architecture": "Xtensa",
    "framework": "Arduino-ESP32",
    "firmware_version": "0.1.0"
  },
  "capabilities": {
    "memory.free_heap": "supported",
    "memory.largest_free_block": "supported",
    "cpu.utilization": "unsupported"
  },
  "metrics": {
    "memory": {
      "free_heap_bytes": 0,
      "minimum_free_heap_bytes": 0,
      "largest_free_block_bytes": 0
    },
    "cpu": {
      "frequency_hz": 0,
      "utilization_percent": null,
      "core_count": 2
    }
  }
}
```

This is illustrative only. Final schema must define units, nullability, optional fields, validation ranges, and semantics. `0` means a real zero measurement; use `null` plus capability state when not measured.

For constrained boards, implement a compact line-delimited JSON or compact binary transport. Start with newline-delimited JSON for inspectability, but avoid heavy dynamic JSON allocation on small AVR devices. A fixed-buffer serializer is preferred for AVR.

## 10. Functional requirements

### Device connectivity
- FR-01: Discover/select a serial port.
- FR-02: Connect/disconnect safely.
- FR-03: Detect protocol version and device identity.
- FR-04: Handle reconnect, reset, malformed frames, and stale telemetry.
- FR-05: Support multiple device sessions in the data model; MVP may connect one device at a time.

### Telemetry
- FR-06: Include sequence number and uptime.
- FR-07: Include a capability manifest.
- FR-08: Normalize metrics into canonical units.
- FR-09: Preserve source and sampling time.
- FR-10: Do not fabricate unsupported metrics.

### Dashboard
- FR-11: Overview page with device identity and health summary.
- FR-12: Memory page with region-specific metrics and time series.
- FR-13: Processor page with supported metrics only.
- FR-14: Diagnostics page with evidence, confidence, and explanation.
- FR-15: Device/session history and export.
- FR-16: Responsive, accessible design with loading/error/empty/disconnected/stale states.

### Diagnostics
- FR-17: Detect sustained downward free-heap trend as a possible leak pattern, not proof.
- FR-18: Compare free heap and largest block where supported.
- FR-19: Warn about low-memory thresholds configurable per device.
- FR-20: Show measurement caveats and likely investigation steps.
- FR-21: Never present an unsupported metric as zero.

### Firmware
- FR-22: Configurable sampling interval.
- FR-23: Configurable telemetry features.
- FR-24: Bounded buffers and bounded frame size.
- FR-25: Report firmware version and adapter capabilities.
- FR-26: Measure and document EMSL's own RAM/flash/CPU overhead.

## 11. Non-functional requirements

- NFR-01: Local-first operation; no cloud dependency for MVP.
- NFR-02: Dashboard remains usable on mobile and desktop.
- NFR-03: Protocol is versioned and backward-compatible where practical.
- NFR-04: Firmware telemetry has bounded memory use.
- NFR-05: Gateway validates all incoming frames and handles malformed input.
- NFR-06: No blocking telemetry operation should disrupt time-critical firmware tasks.
- NFR-07: Diagnostics must explain uncertainty.
- NFR-08: Tests cover schema validation, parser robustness, reconnect, and adapter capability behavior.
- NFR-09: Security: bind local services to loopback by default; do not expose unauthenticated remote control endpoints.
- NFR-10: Demo/simulated data must be persistently labeled.

## 12. UX and visual design

Use the “Field Instrument / Living Lab” direction:
- Warm paper canvas, botanical green, moss, citrus accent, clay warning.
- Editorial serif headings + legible sans-serif interface.
- Whitespace and clear hierarchy.
- Timeline-first memory visualization.
- No generic neon/cyberpunk admin template.
- No unnecessary glassmorphism, 3D ornament, or card grid overload.
- Accessible semantic colors and labels.
See `DESIGN_DIRECTION.md`.

## 13. Suggested technology choices

Keep choices replaceable; document decisions in ADRs.

- Firmware MVP: C++ (Arduino framework) for ESP32 and AVR adapters.
- Optional safety module: Rust `no_std` for selected portable logic where toolchain and target support are validated.
- ESP32 deeper diagnostics: optional ESP-IDF integration.
- Gateway: Python (FastAPI/asyncio) or Rust. Choose one for MVP; Python is faster for iteration, Rust is suitable if gateway robustness/performance is a project goal.
- Frontend: React + TypeScript + Vite.
- Realtime: WebSocket.
- Charts: ECharts or Chart.js.
- Local persistence: SQLite.
- Tests: platform-native firmware tests where possible, host-side unit tests, gateway tests, frontend component tests, protocol fixtures.

## 14. Security, privacy, and reliability

- Local-only default.
- No remote firmware flashing or arbitrary command execution in MVP.
- Validate serial frames, lengths, numeric ranges, and protocol versions.
- Use a maximum frame size and rate limit incoming messages.
- Avoid storing sensitive user data; session files contain device telemetry only.
- Make data retention configurable.
- Clearly distinguish device-reported time from gateway receive time.
- Ensure a disconnect does not leave stale values looking live.

## 15. Risks and mitigations

| Risk | Mitigation |
|---|---|
| Board APIs differ | Capability-driven adapters and platform-specific tests |
| CPU utilization unavailable | Report unsupported; do not infer from clock |
| Monitoring overhead affects device | Fixed buffers, low sampling rate, overhead benchmarks |
| False leak alerts | Trend windows, baseline, confidence, cautious wording |
| Serial protocol parsing errors | Framing, schema validation, fuzz/negative tests |
| Rust target/toolchain limitations | Make Rust optional and validate target matrix early |
| Dashboard looks generic | Enforce the design direction and review screenshots |
| Feature scope expands too quickly | Strict phase gates and MVP target matrix |

## 16. Milestones and phase plan

1. Phase 1 — Repository foundation, architecture, protocol contract.
2. Phase 2 — ESP32 firmware adapter.
3. Phase 3 — Gateway and serial transport.
4. Phase 4 — Web dashboard and live visualization.
5. Phase 5 — Diagnostics engine.
6. Phase 6 — Rust integration / memory-safe modules.
7. Phase 7 — Arduino AVR adapter.
8. Phase 8 — Additional MCU adapter framework and first expansion target.
9. Phase 9 — Optimization advisor, stress testing, release hardening.

## 17. Definition of Done

A feature is done only when:
- implementation and tests are present;
- unsupported conditions are handled;
- docs and examples are updated;
- resource overhead is measured for firmware changes;
- error/loading/disconnected states are covered;
- no fake metrics or misleading diagnostic claims are present;
- build/test commands and results are recorded.

## 18. Reference documentation

- ESP-IDF heap debugging: https://docs.espressif.com/projects/esp-idf/en/stable/esp32/api-reference/system/heap_debug.html
- ESP-IDF memory allocation: https://docs.espressif.com/projects/esp-idf/en/latest/esp32/api-reference/system/mem_alloc.html
- Rust Embedded Book: https://docs.rust-embedded.org/book/
- embedded-hal: https://docs.rs/embedded-hal/latest/embedded_hal/
- Arduino memory guide: https://docs.arduino.cc/learn/programming/memory-guide/
- PlatformIO platforms: https://docs.platformio.org/en/latest/platforms/index.html
