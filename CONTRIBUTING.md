# Contributing

Keep platform APIs inside exact-target adapter directories and keep the protocol/diagnostics independent of vendor libraries. New metrics need a name, unit, semantics, valid source, capability state, null behavior, protocol fixture, and boundary test. Never describe a compile as hardware-tested.

Run the Python unittest suite, root dashboard tests/build, and gateway dashboard state tests before submitting. Rust and all three firmware targets are in CI; local developers can run the exact commands in README. Update the support matrix and overhead report only with real build/measurement evidence. Do not include credentials, customer telemetry, or private serial captures in fixtures.

The stable protocol is documented in `docs/protocol/PROTOCOL_V1.md`. Breaking field or semantic changes require a new protocol major version and migration fixtures. Diagnostic recommendations must cite evidence and retain caveats.
