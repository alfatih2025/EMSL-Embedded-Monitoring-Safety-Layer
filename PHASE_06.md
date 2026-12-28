# Phase 6 — Rust Integration & Memory-Safe Modules

**Primary agent:** Codex  
**Supporting agent:** GitHub Copilot for FFI review and tests

## Objective
Introduce Rust where it provides measurable value, without forcing a full rewrite or assuming Rust eliminates all memory problems.

## Scope
- Evaluate target/toolchain support.
- Add one isolated `no_std` Rust module or host-side Rust component.
- Define safe C ABI boundary if firmware hybrid is selected.
- Benchmark size, RAM, execution time, and integration complexity.
- Document unsafe code and FFI invariants.

## Prompt for Codex
Evaluate and implement a narrowly scoped Rust integration for EMSL. Read the Rust Embedded Book and the current target support documentation before selecting the target. Do not port the entire firmware merely to use Rust.

Choose one of these options based on validated toolchain support:
A. `no_std` Rust library for portable bounded-buffer/protocol validation logic compiled for a supported MCU target; or
B. Rust host-side diagnostics/protocol component if target support makes firmware integration impractical for the MVP.

If using C ABI/FFI:
- expose a small stable C ABI;
- use fixed-width integer types and explicit buffer lengths;
- avoid passing Rust-owned heap objects across the boundary;
- document pointer validity, alignment, lifetime, ownership, and error semantics;
- keep unsafe blocks minimal and commented;
- never assume Rust can make unsafe C/C++ callers safe.

Implement tests and compare against the C/C++ equivalent. Measure flash size, static RAM, dynamic allocation behavior, execution time, and firmware overhead. Record target/toolchain versions and limitations. Rust integration is optional at runtime and must not break the C++-only build.

## Prompt for GitHub Copilot
Review Rust code, `unsafe` blocks, FFI signatures, buffer bounds, integer conversions, and error paths. Add tests for boundary conditions and cross-language contract fixtures. Flag any claim that Rust automatically prevents all memory errors.

## Acceptance criteria
- [ ] Rust target/toolchain support is documented.
- [ ] Integration is isolated and optional.
- [ ] FFI contracts are explicit if used.
- [ ] Unsafe code is minimized and reviewed.
- [ ] C++-only build still works.
- [ ] Benchmarks compare size, RAM, and execution time.
