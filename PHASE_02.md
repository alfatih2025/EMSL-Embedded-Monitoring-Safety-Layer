# Phase 2 — ESP32 Firmware Adapter

**Primary agent:** Codex  
**Supporting agent:** GitHub Copilot for API review, tests, and code quality  
**Target:** ESP32 DevKit V1 / classic ESP32, USB serial

## Objective
Build a low-overhead ESP32 firmware agent that emits protocol v1 telemetry and a capability manifest.

## Scope
- ESP32 Arduino framework adapter first.
- Device/firmware identity.
- Memory telemetry.
- CPU clock/core metadata where valid.
- Serial framing.
- Configurable sampling interval and feature flags.
- No web dashboard yet.

## Metrics
Use platform APIs only when available and verified for the chosen framework version:
- Free heap.
- Minimum free heap since boot.
- Largest free heap block.
- Heap total / region details only if semantics are correct.
- CPU frequency.
- Core count / chip model / revision if exposed.
- Uptime.
- Stack high-water mark only for a known task and valid API.
- CPU utilization must remain unsupported until a defensible measurement implementation exists.

## Prompt for Codex
Implement the ESP32 classic adapter described by the EMSL protocol v1. Read the PRD, protocol specification, and Phase 1 decisions before coding. Use the selected ESP32 Arduino toolchain and pin documented dependency/toolchain versions.

Build a small firmware agent that:
1. Emits a device hello/capability manifest on startup.
2. Emits periodic telemetry at a configurable interval.
3. Uses bounded buffers and avoids repeated heap allocation in the telemetry path.
4. Uses the correct ESP32 APIs for free heap, minimum free heap, largest free block, chip model, CPU frequency, core count, and uptime.
5. Clearly labels unavailable/unsupported metrics.
6. Uses a monotonically increasing sequence number.
7. Does not block time-critical application work; keep serialization and serial writes bounded.
8. Provides compile-time options to disable optional metrics and change sample interval.
9. Exposes an example sketch with a normal application loop.
10. Reports firmware version and protocol version.

Do not report CPU utilization unless you implement and validate a real measurement method with a documented sampling window and limitations. Do not confuse total free heap with largest free block. Do not claim that a falling free heap proves a leak.

Add a host-side or hardware-in-loop test plan. Add a resource-overhead measurement note: baseline firmware versus EMSL-enabled firmware, including static RAM, flash size, free heap, and sampling cost. Include serial output examples. Ensure the telemetry buffer cannot overflow silently.

## Prompt for GitHub Copilot
Review the ESP32 adapter for incorrect API semantics, unnecessary allocations, unbounded strings, blocking behavior, missing null/unsupported handling, and inaccurate labels. Add unit tests for serialization and boundary cases. Suggest optimizations only when they preserve correctness and readability.

## Acceptance criteria
- [ ] ESP32 project compiles reproducibly.
- [ ] Device hello and telemetry frames validate against protocol v1.
- [ ] Free heap, minimum free heap, and largest block are correctly sourced.
- [ ] CPU frequency is not labeled as utilization.
- [ ] Sampling interval and optional features are configurable.
- [ ] Serial frame size is bounded and overflow is handled.
- [ ] EMSL overhead is measured and documented.
