# Adapter authoring

1. Select one exact board/framework and pin its toolchain in a target-specific PlatformIO config.
2. Implement the common hello identity/capability contract and periodic telemetry with the protocol units and v1 fixture shape.
3. Give device identity a stable, target-appropriate source and generate a new session ID on reset.
4. Mark only measurements backed by a real API as `supported`; keep utilization unsupported unless measured with a validated method. Keep physical capacity separate from free allocator values.
5. Use a fixed buffer, check every formatter result, enforce `EMSL_MAX_FRAME_BYTES`, count/report drops without unbounded error output, and use bounded serial writes.
6. Add valid hello and telemetry fixtures, run the host conformance tests, build with the pinned platform, and record the actual result.
7. Measure firmware overhead as described in [overhead measurement](overhead-measurement.md). Record hardware-test status separately from compile status.

Vendor APIs and platform headers belong under `firmware/<target>/`; the gateway and diagnostics consume only canonical protocol fields.
