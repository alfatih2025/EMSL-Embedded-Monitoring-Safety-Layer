# Firmware overhead measurement

No physical overhead numbers are published yet. Do not treat placeholder figures as measurements. For each exact board, record baseline and EMSL builds made with the same compiler, framework, optimization flags, and application workload.

Record: board/MCU/revision, compiler/toolchain versions, build flags, static RAM, flash/text size, minimum/free heap where available, largest free block where valid, sampling interval, telemetry features, serial baud, bytes/frame, serialization duration, and sampling CPU time. Capture at least 30 seconds after warm-up and a repeatable longer soak. Repeat with each optional metric enabled/disabled. For AVR, include linker map and SRAM headroom under the application's worst-case stack. Never infer dynamic heap on AVR from unrelated free-SRAM estimates.

Use `reports/overhead-template.md`; replace `NOT MEASURED` only with reproducible observations and attach build output/conditions.
