# EMSL serial protocol v1

EMSL uses newline-delimited UTF-8 JSON, one object per frame. Protocol version is the string `1.0`. Gateway receive time is recorded by the gateway; device `timestamp_ms` is optional and is not trusted for freshness. Frames are capped at 512 bytes including the terminating newline. The gateway reads bounded chunks, discards an oversized record through its next newline, and reports malformed JSON, schema violations, unsupported versions, and oversized records without terminating the gateway.

## Capability states

Each metric capability has one of `supported`, `unsupported`, `unavailable`, or `disabled`. `null` means no numeric measurement is present; it never means zero. A real zero is serialized as `0`. CPU frequency is in hertz and is never CPU utilization. Free heap is distinct from physical SRAM capacity and from the largest contiguous free block.

## Hello frame

Exactly one `hello` frame should be emitted after startup/reset and before telemetry. It identifies the device and session and declares its capabilities. The session ID changes after a device restart or new sampling session.

```json
{"protocol_version":"1.0","type":"hello","device_id":"esp32-classic-01","session_id":"boot-0001","sequence":0,"uptime_ms":0,"sampling_interval_ms":2000,"platform":{"vendor":"Espressif","mcu":"ESP32","board":"ESP32 DevKit V1","architecture":"Xtensa","framework":"Arduino-ESP32","firmware_version":"0.1.0"},"capabilities":{"memory":{"free_heap":"supported","heap_min":"supported","largest_block":"supported"},"cpu":{"frequency":"supported","cores":"supported","utilization":"unsupported"}},"simulated":false}
```

## Telemetry frame

`sequence` increases by one for each emitted telemetry sample. A discontinuity is observable loss, not silently repaired. `uptime_ms` resets on device restart. `sampling_interval_ms` is the configured interval.

```json
{"protocol_version":"1.0","type":"telemetry","device_id":"esp32-classic-01","session_id":"boot-0001","sequence":1,"uptime_ms":2000,"timestamp_ms":null,"sampling_interval_ms":2000,"metrics":{"memory":{"free_heap_bytes":172000,"minimum_free_heap_bytes":168000,"largest_free_block_bytes":120000},"cpu":{"frequency_hz":240000000,"core_count":2,"utilization_percent":null}},"simulated":false}
```

The canonical schema is [`emsl-frame-v1.schema.json`](../../src/emsl/schemas/emsl-frame-v1.schema.json). Capability names are grouped and abbreviated to keep AVR hello frames bounded: `memory.free_heap` maps to `metrics.memory.free_heap_bytes`; `memory.heap_min` to `minimum_free_heap_bytes`; `memory.largest_block` to `largest_free_block_bytes`; `memory.sram_total` to `sram_total_bytes`; `memory.free_sram_estimate` to `free_sram_estimate_bytes`; `memory.stack_high_water` to `stack_high_water_mark_bytes`; `cpu.frequency` to `frequency_hz`; `cpu.cores` to `core_count`; and `cpu.utilization` to `utilization_percent`. The gateway normalizes aliases to canonical names. The hello capability manifest is authoritative for support state; telemetry frames may omit capabilities to save bandwidth. Unknown fields are rejected in v1 to prevent silent contract drift. A future protocol version may define extensions.

## AVR serialization note

AVR uses fixed-size character buffers and `snprintf`, never Arduino `String` or a dynamic JSON tree. Worst-case line length must be checked at runtime and by the fixture conformance tests. The current shared limit is 512 bytes; this is a significant SRAM allocation on a 2 KB board and must be measured on the target. If it proves too expensive, a versioned compact AVR profile is required instead of silently weakening the limit.
