# EMSL — Embedded Monitoring & Safety Layer

EMSL is a local-first embedded monitoring framework. Firmware adapters send bounded protocol-v1 telemetry over USB serial. A Python gateway validates frames, keeps local session history, exposes REST/WebSocket updates, and runs evidence-based diagnostics. A local dashboard explains the measurements and clearly labels synthetic data.

> **Status:** Developer preview in progress. Host-side protocol/gateway/diagnostic work is being implemented and tested. Embedded builds and physical board measurements are not claimed unless a support-matrix entry says so.

## Features available in this checkpoint

- **Protocol v1:** bounded newline-delimited JSON, a 512-byte maximum frame, hello capability declaration, telemetry sequence/uptime, JSON Schema, sample ESP32/AVR/RP2040 frames, parser/framer, and explicit unsupported/null semantics.
- **Python gateway:** loopback-first REST and WebSocket service, USB serial selection/connect/disconnect, bounded frame parsing, device/session tracking, sequence-gap and uptime-reset events, reconnect-safe teardown, and stale-data status.
- **Local persistence:** SQLite sessions, events, and telemetry samples; versioned JSON session export/import and CSV export.
- **Simulator:** labeled healthy, slow free-heap decline, noisy, and reconnect/reset scenarios; no simulated sample is presented as live hardware.
- **Diagnostics:** configurable low-heap warning, warm-up-aware sustained heap trend, largest-block heuristic, stack peak-use warning only when a valid limit is provided, stale telemetry and repeated reset/reconnect handling. Rules suppress unsupported metrics and include evidence, time window, confidence, thresholds, and caveats.
- **Optimization Advisor:** evidence-linked investigation suggestions with a verify-before-changing note; it does not claim to repair firmware.
- **Firmware source:** Arduino ESP32 classic, Arduino Uno R3/ATmega328P, and one Raspberry Pi Pico/RP2040 adapter using fixed buffers and bounded frame writes.
- **Optional Rust module:** isolated `no_std` length/sequence helpers with a primitive C ABI; it is not required by the C++ firmware path.
- **Dashboards:** the root React/Vite application follows the Phase 4 field-instrument direction and includes overview, memory, processor, diagnostics, devices/sessions, and settings pages. `apps/dashboard/` is a dependency-free gateway-connected interface with REST/WebSocket updates, capability states, stale/disconnected states, and a persistent simulated-data badge.
- **Verification assets:** host tests, protocol fixtures, stress/soak guidance, adapter/support documentation, and release checklist. See the status table below for what has actually been run.

## Phase status

| Requested phase | Implemented in source/docs | Verification status |
|---|---|---|
| 1 — Foundation and protocol | Monorepo layout, architecture ADR, v1 schema/fixtures, capabilities, units, framing limit, bounded C++ helper | Python and host C++ checks run |
| 2 — ESP32 adapter | Arduino-ESP32 source, heap/minimum/largest block, CPU frequency/cores, sampling config, bounded serializer | PlatformIO build and board test **not run** in this environment |
| 3 — Gateway and serial | Python gateway, serial API, SQLite, WebSocket, simulator, stale/reset/sequence handling | Host integration tests; real serial hardware **not tested** |
| 4 — Web dashboard (adjacent phase, landed from remote while checkpoint was being prepared) | React/TypeScript pages, responsive layout, simulated mode, charts and UI state tests | Dashboard tests/build to be checked after merge; gateway API wiring still pending in the root React dashboard |
| 5 — Diagnostics | Low heap, warm-up and sustained trend, largest block heuristic, explicit stack peak-use semantics, reset/reconnect, stale handling | Deterministic host tests |
| 6 — Rust integration | Optional `no_std` helper and C ABI | Cargo unavailable here; Rust tests/build **not run** |
| 7 — AVR Uno | Fixed-buffer AVR adapter and free-SRAM estimate; unsupported heap/stack/utilization labels | PlatformIO build and hardware overhead **not measured** |
| 8 — Adapter expansion | Conformance contract and exact Raspberry Pi Pico/RP2040 adapter | PlatformIO build and physical validation **not run** |
| 9 — Hardening | Advisor, bounded session import/export, simulator scenarios, stress/soak scripts, CI workflow, security/contribution docs | Host suites and short stress run checked; longer soak and physical overhead measurements pending |

The root React/Vite dashboard and `apps/dashboard/` gateway-connected preview coexist for now. The React app still needs its live API/WebSocket client connected to the gateway contract; the static preview is the current live gateway surface.

## Requirements

- Python 3.11+
- Node.js 20+ for the dependency-free dashboard state tests
- PlatformIO Core 6.x for embedded builds (not needed for gateway or simulator)
- A USB data cable, supported board, serial permissions, and hardware for physical tests
- Rust/Cargo only for the optional Rust module

## Install and run the gateway

```bash
python -m venv .venv
. .venv/bin/activate                 # Windows: .venv\Scripts\activate
python -m pip install -e '.[dev]'
emsl-gateway
```

The gateway binds to `127.0.0.1:8765`. Open the dashboard at <http://127.0.0.1:8765/> and API docs at <http://127.0.0.1:8765/api/docs>. SQLite defaults to `~/.emsl/emsl.sqlite`; set `EMSL_DB_PATH` or pass `--db PATH` to select another location. The CLI rejects non-loopback hosts.

Available API groups:

- `GET /api/health`, `/api/ports`, `/api/devices`, `/api/sessions`
- `POST /api/connect`, `/api/disconnect`
- `POST /api/simulator/start`, `/api/simulator/stop`
- `GET /api/sessions/{id}`, `/samples`, `/export?format=json|csv`
- `POST /api/sessions/import`
- `GET /api/devices/{id}/diagnostics`
- `WS /ws/telemetry`

## Run the React dashboard

The root Vite dashboard is currently a local simulated-data interface. Start it separately from the gateway:

```bash
npm ci
npm run dev -- --host 127.0.0.1 --port 4173
```

The gateway-served dashboard at `http://127.0.0.1:8765/` is the API/WebSocket-connected preview.

## Use the simulator

Use the dashboard's **Start demo** control, or call:

```bash
curl -X POST http://127.0.0.1:8765/api/simulator/start \
  -H 'Content-Type: application/json' \
  -d '{"scenario":"leak","interval_ms":1000}'
```

Scenarios: `healthy`, `leak`, `noisy`, and `reconnect`. The `simulated` field is set in every frame and the dashboard keeps a visible `SIMULATED DATA` badge.

A standalone fixture stream can be printed with:

```bash
emsl-simulator --scenario healthy --interval-ms 1000 --count 10
```

## Protocol and metric semantics

Every line is a UTF-8 JSON object with `protocol_version: "1.0"`. Frames over 512 bytes including newline are rejected; an oversized line is discarded through the next newline and the gateway continues. A `hello` declares `device_id`, new `session_id`, platform, sampling interval, and nested memory/CPU capability states. Telemetry reports monotonically increasing sequence and uptime. The gateway records its own receive time for freshness.

Capability states are `supported`, `unsupported`, `unavailable`, and `disabled`. `null` means no numeric measurement; a measured zero is `0`. Unsupported metrics cannot carry numeric values. Physical SRAM, free heap, minimum free heap, largest contiguous free block, and free-SRAM estimate are distinct. CPU frequency never means CPU utilization. See [protocol v1](docs/protocol/PROTOCOL_V1.md) and the [JSON Schema](src/emsl/schemas/emsl-frame-v1.schema.json).

## Firmware builds

Each adapter has a pinned PlatformIO environment:

```bash
pio run -d firmware/esp32
pio run -d firmware/avr
pio run -d firmware/rp2040
```

Build output and exact toolchain versions must be recorded before changing a support-matrix row to compile-tested. No hardware measurements are published yet. AVR's 512-byte static frame buffer uses a significant share of its 2 KB SRAM; its real application headroom must be measured before treating the adapter as release-ready.

## Local checks

```bash
python -m unittest discover -s tests -v
python -m compileall -q src tests
npm test
npm run build
npm test --prefix apps/dashboard
python scripts/stress_gateway.py --count 40
python scripts/soak_gateway.py --duration-seconds 60
python -m json.tool src/emsl/schemas/emsl-frame-v1.schema.json >/dev/null
```

The stress script starts an in-process gateway and simulator. The soak script connects to a gateway already running at `127.0.0.1:8765` and runs for one minute by default. The C++ bounded-helper unit check runs as part of Python unittest discovery when a host C++ compiler is available.

Rust checks, once Cargo is installed:

```bash
cargo test --manifest-path firmware/rust-bounded/Cargo.toml
```

## What is still not complete

- Compile the ESP32, Uno, and Pico firmware with the pinned PlatformIO targets; fix any platform API/version issues and attach build logs.
- Test each exact board over USB serial, including startup/reset/session IDs, reconnects, stale status, sequence gaps, supported/unsupported metrics, and dropped-frame behavior.
- Measure baseline-versus-EMSL flash, static SRAM, heap, sampling CPU time, serial bandwidth, and realistic AVR stack/SRAM headroom. Current report is explicitly marked `NOT MEASURED`.
- Run the optional Rust tests/build and document cross-language comparison results; Cargo was unavailable during implementation.
- Run a longer gateway soak/load test and confirm SQLite recovery under process restart and disk errors. Only the short stress run has been exercised in this environment.
- Wire the root React/Vite dashboard to the gateway REST/WebSocket contract and remove duplicate static-preview behavior after parity is verified.
- Complete a browser accessibility and screenshot review against the connected gateway and simulated/live states.
- Add or validate JSON schema/runtime consistency, more parser fuzz cases, and exact platform support documentation from actual test evidence.
- Review dependency versions and security/update policy before a tagged developer-preview release.

The [support matrix](docs/support-matrix.md), [release checklist](docs/release-checklist.md), and [overhead report](reports/overhead-template.md) distinguish implemented source from verified hardware results. Do not mark an adapter hardware-tested from simulator or compile output alone.

## Documentation map

- [Architecture and decisions](docs/architecture.md), [ADR 0001](docs/adr/0001-technology-and-protocol.md)
- [Protocol v1](docs/protocol/PROTOCOL_V1.md), [adapter SDK](docs/adapter-sdk.md)
- [Installation](docs/installation.md), [troubleshooting](docs/troubleshooting.md)
- [Support matrix](docs/support-matrix.md), [hardware procedure](docs/hardware-test-procedure.md)
- [Overhead measurement](docs/overhead-measurement.md), [release checklist](docs/release-checklist.md)
- Phase prompts and product intent: [PRD](PRD_EMSL.md), [Phase 1](PHASE_01.md) through [Phase 9](PHASE_09.md), [design direction](DESIGN_DIRECTION.md)
