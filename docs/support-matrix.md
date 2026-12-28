# Board support matrix

| Exact target | MCU | Framework / transport | Implemented metrics | Build status | Hardware-tested | Notes |
|---|---|---|---|---|---|---|
| ESP32 DevKit V1 (classic) | ESP32 | Arduino-ESP32 / USB serial | Free/minimum heap, largest free block, CPU frequency, core count, uptime | Source added; PlatformIO build not run here | No | CPU utilization is unsupported |
| Arduino Uno R3 | ATmega328P | Arduino AVR / USB serial | SRAM capacity, estimated free SRAM, clock, uptime | Source added; PlatformIO build not run here | No | No heap, stack, or utilization claim; fixed buffer |
| Raspberry Pi Pico | RP2040 | Arduino-Pico / USB serial | SRAM capacity, free heap, clock, core count, uptime | Source added; PlatformIO build not run here | No | One exact board, not whole RP2040 family |
| Simulator | Simulated ESP32 profile | Gateway HTTP/WebSocket | Labeled synthetic metrics | Host-testable | Not applicable | Persistent `simulated` marker; never presented as hardware |

“Source added” is not a successful compile. Update this matrix only after recording toolchain versions and evidence from the corresponding build or physical test.
