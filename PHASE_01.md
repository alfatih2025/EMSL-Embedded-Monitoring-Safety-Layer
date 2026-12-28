# Phase 1 — Repository Foundation, Architecture & Protocol Contract

**Primary agent:** Codex  
**Supporting agent:** GitHub Copilot for review and test scaffolding  
**Gate:** Do not implement device telemetry or dashboard features before the contracts are agreed.

## Objective
Create a maintainable monorepo foundation, define component boundaries, select MVP toolchains, and specify the versioned telemetry protocol.

## Scope
- Monorepo structure.
- Architecture overview and ADRs.
- Protocol v1 schema and examples.
- Capability-state model.
- Coding standards, test strategy, CI baseline.
- No production firmware or dashboard implementation yet.

## Suggested structure
```text
emsl/
  apps/
    dashboard/
    gateway/
  firmware/
    common/
    esp32/
    avr/
  packages/
    protocol/
    diagnostics/
  docs/
    architecture/
    protocol/
    decisions/
  tests/
    fixtures/
  scripts/
  README.md
  CONTRIBUTING.md
```
Adjust if a simpler structure is demonstrably better; document the reason.

## Required design decisions
1. Choose one gateway implementation for MVP (Python recommended for iteration, or Rust if justified).
2. Choose frontend baseline (React + TypeScript + Vite).
3. Choose ESP32 initial framework (Arduino-ESP32 for accessibility, while leaving room for ESP-IDF-specific adapter).
4. Define newline-delimited JSON protocol v1 with strict maximum frame size. Keep AVR serialization fixed-buffer and avoid dynamic JSON allocation.
5. Define metric states: `supported`, `unsupported`, `unavailable`, `disabled`.
6. Define metric semantics and units. Null is not zero.
7. Decide stable device identity behavior and session identity behavior.
8. Define protocol version compatibility policy.

## Prompt for Codex
You are the lead systems architect for EMSL, an embedded monitoring and diagnostics framework. Read `PRD_EMSL.md` and `DESIGN_DIRECTION.md` completely. Establish the repository foundation only. Create the monorepo layout, architecture diagrams, protocol v1 specification, JSON schema or equivalent validator, sample valid/invalid telemetry fixtures, capability-state definitions, coding conventions, test strategy, and ADRs for major technology choices. Do not implement full firmware, gateway, or UI yet.

The protocol must distinguish physical memory capacity, free heap, minimum free heap, largest contiguous free block, stack measurements, flash, and CPU metrics. Every metric needs units, semantics, source, and availability state. CPU frequency must never be treated as utilization. Do not use zero for unsupported metrics. Include sequence number, uptime, firmware version, board/MCU identity, protocol version, and sampling information. Specify a bounded maximum frame size and parser behavior for malformed/oversized frames.

Prefer a compact, inspectable protocol. Explain why newline-delimited JSON is suitable for MVP and how AVR will serialize with a fixed-size buffer. Include at least one complete ESP32 fixture and one constrained AVR fixture. Add tests for schema validation and invalid states. Keep the design extensible without pretending every board exposes the same metrics.

At the end, report files created, decisions made, commands to run tests, test results, and unresolved questions. Do not silently make broad assumptions.

## Prompt for GitHub Copilot
Review the Phase 1 architecture and protocol artifacts. Find ambiguities, schema inconsistencies, missing units, unsafe assumptions, and compatibility gaps. Add or improve focused tests and documentation only. Do not redesign the architecture without explaining the issue and proposing an ADR.

## Acceptance criteria
- [ ] Repository layout and README exist.
- [ ] PRD and design direction are linked from README.
- [ ] Protocol v1 is documented and versioned.
- [ ] Capability states and null semantics are explicit.
- [ ] ESP32 and AVR sample frames exist.
- [ ] Parser limits and malformed-frame behavior are specified.
- [ ] Schema/contract tests pass.
- [ ] At least one ADR records gateway and firmware choices.
