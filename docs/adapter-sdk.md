# Adapter SDK and conformance

An adapter must provide: startup identity, stable device ID, new session ID per boot/session, capability map, monotonic sequence, uptime, sampling interval, canonical metric units, and bounded newline serialization. Firmware must not claim `supported` without a real method. Use `null` for absent values; do not report CPU frequency as utilization. Adapter-specific vendor APIs stay in `firmware/<target>/`.

The host conformance suite validates protocol schema, capability-state values, metric null/zero distinction, maximum frame length, sequence behavior, and fixtures for each adapter. The exact tested support matrix is in [support-matrix.md](support-matrix.md). A target marked compile-tested is not implicitly hardware-tested.
