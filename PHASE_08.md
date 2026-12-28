# Phase 8 — Adapter SDK & Additional MCU Expansion

**Primary agent:** Codex  
**Supporting agent:** GitHub Copilot for adapter conformance tests

## Objective
Turn the initial ESP32/AVR implementations into a reusable adapter model and add one expansion target only after conformance tests are in place.

## Candidate expansion targets
- RP2040 / Raspberry Pi Pico.
- STM32 family (select one exact board and framework).
- ESP32-S3 or ESP32-C3.
- ESP8266.

Do not claim a whole family is supported after testing only one board.

## Prompt for Codex
Design and implement an EMSL adapter SDK and conformance suite based on the working ESP32 and AVR adapters. Define a clear adapter interface for:
- initialization;
- board/MCU identity;
- capability manifest;
- sampling;
- metric normalization;
- bounded serialization;
- error reporting.

The core must not depend on vendor-specific APIs. Vendor code belongs in adapter packages. Add a conformance test suite that validates protocol compatibility, capability honesty, units, null semantics, frame bounds, sequence behavior, and unsupported metrics.

Select one expansion target (prefer RP2040 or one exact STM32 board) based on toolchain availability and available hardware for real testing. Implement only that exact board/framework combination. Document what has and has not been physically tested. Do not claim broad family support without a board matrix.

Add a support matrix with columns for exact board, MCU, framework, transport, metrics, build status, hardware-tested status, and known limitations.

## Prompt for GitHub Copilot
Review adapter API ergonomics and conformance tests. Check for vendor leakage into the core, inconsistent metric names, and false support claims. Improve examples and developer documentation.

## Acceptance criteria
- [ ] Adapter interface is documented and stable.
- [ ] ESP32 and AVR pass the same conformance suite.
- [ ] One additional exact board target is implemented and validated.
- [ ] Support matrix distinguishes compile-tested from hardware-tested.
- [ ] Adding an adapter does not require dashboard-specific conditionals.
