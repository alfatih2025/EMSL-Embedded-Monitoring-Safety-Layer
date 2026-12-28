# Phase 7 — Arduino AVR Adapter (Uno R3 / ATmega328P)

**Primary agent:** Codex  
**Supporting agent:** GitHub Copilot for constrained-buffer and test review

## Objective
Add the first constrained-memory adapter to prove EMSL can degrade gracefully on a 2 KB SRAM-class board.

## Scope
- Arduino Uno R3 / ATmega328P.
- USB serial.
- Fixed-size telemetry buffer.
- SRAM/free-SRAM estimate using a documented AVR-specific method.
- MCU/clock/build metadata.
- No invented heap, CPU utilization, or stack metrics.

## Prompt for Codex
Implement an Arduino AVR adapter for Uno R3 / ATmega328P using the EMSL protocol. This board has extremely limited SRAM, so prioritize predictable resource usage.

Requirements:
1. Use fixed-size character buffers and bounded formatting.
2. Avoid `String`, dynamic allocation, and large JSON libraries in the telemetry path.
3. Report MCU identity, board profile, clock frequency, uptime, firmware version, and only validated memory metrics.
4. Clearly distinguish SRAM capacity from estimated free SRAM.
5. Do not invent a heap metric if the AVR runtime does not expose a meaningful heap.
6. Do not claim CPU utilization or stack usage unless implemented with a valid, documented method.
7. Include compile-time feature switches and a conservative sampling interval.
8. Measure the firmware's own SRAM and flash overhead.
9. Verify the telemetry frame fits the configured maximum buffer with worst-case values.
10. Keep serial output non-blocking or bounded enough not to disrupt application behavior.

Create a minimal example sketch and a hardware test procedure. Compare baseline sketch resource usage against EMSL-enabled sketch. Add a clear capability manifest that differs from ESP32.

## Prompt for GitHub Copilot
Review the AVR adapter for SRAM pressure, stack usage, buffer overrun risks, `printf`/formatting cost, hidden allocations, and protocol compatibility. Add compile-time checks or tests for frame bounds. Ensure unsupported metrics remain unsupported.

## Acceptance criteria
- [ ] Uno R3 firmware compiles.
- [ ] Telemetry fits fixed buffer under worst-case test.
- [ ] No `String` or dynamic JSON allocation in telemetry path.
- [ ] Capability manifest accurately reflects AVR limitations.
- [ ] SRAM and flash overhead are measured.
- [ ] Gateway and dashboard can display AVR data without special UI forks.
