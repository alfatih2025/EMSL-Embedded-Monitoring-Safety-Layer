# Architecture

```text
ESP32 / Uno / Pico firmware -> USB serial -> Python gateway -> SQLite
                                                | REST + WebSocket
                                                v
                                      local dashboard / clients
```

- `src/emsl/protocol.py`: bounded v1 parser/validator and newline framer.
- `src/emsl/gateway.py`: loopback FastAPI REST/WebSocket gateway, serial lifecycle, simulator.
- `src/emsl/storage.py`: local SQLite session/sample/event persistence and versioned JSON/CSV export.
- `src/emsl/diagnostics.py`: deterministic capability-aware rules independent of HTTP and UI.
- `src/emsl/advisor.py`: evidence-linked, cautious recommendations.
- `firmware/`: Arduino ESP32, Uno AVR, and exact RP2040 Pico adapters; all use fixed-size serialization buffers.
- `firmware/rust-bounded/`: optional isolated `no_std` bounded-helper module with a narrow C ABI.
- `apps/dashboard/`: static, dependency-free local dashboard consuming gateway APIs and WebSocket events.

All HTTP services bind to loopback by default. There is no remote control, flashing, or command execution endpoint. The dashboard is a read-only presentation surface except for explicit serial connect/disconnect and simulator controls.
