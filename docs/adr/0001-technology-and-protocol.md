# ADR 0001: Gateway, firmware, frontend, and protocol baseline

- **Status:** Accepted for developer preview
- **Gateway:** Python 3.11+, FastAPI, pyserial, SQLite. This favors fast iteration and host-side parser/diagnostic tests.
- **Dashboard:** Dependency-free static HTML/CSS/JavaScript served by the gateway. Phase 4 was not selected for implementation in this request; this keeps the MVP browser surface small while satisfying Phase 3 stream inspection and Phase 9 state checks.
- **Firmware:** Arduino framework: ESP32 classic, Uno R3/ATmega328P, and Raspberry Pi Pico/RP2040. PlatformIO pins platform versions.
- **Protocol:** newline-delimited UTF-8 JSON v1, 512-byte maximum frame, hello capability manifest, telemetry records with sequence and uptime, null for unavailable numeric values.
- **Storage:** SQLite WAL, local file under `~/.emsl` unless `EMSL_DB_PATH` or `--db` overrides it.
- **Rust:** optional `no_std` bounded helper with primitive C ABI; C++-only builds do not depend on it.

The gateway binds to loopback. Real hardware build/measurement status is reported separately from host tests; no board or embedded toolchain was available in the implementation environment.
