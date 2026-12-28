# Troubleshooting

- **No serial ports appear:** connect a board/data-capable USB cable, check OS serial permissions and driver, then refresh ports. A charge-only cable cannot provide serial data.
- **Gateway reports a rejected frame:** inspect the exact line for UTF-8/JSON validity, protocol version `1.0`, required fields, values, and the 512-byte including newline limit. The gateway continues after malformed records.
- **Device is stale:** compare sampling interval, USB link, selected port/baud, and gateway receive time. Stale is based on host receive time, not MCU wall clock.
- **Metric says unsupported/unavailable:** the adapter capability manifest is authoritative. EMSL does not substitute zero. Confirm that the board/framework API really exposes the metric before changing the capability declaration.
- **No free-heap trend diagnostic:** the rule waits for enough consecutive supported samples. A reset clears the trend window; missing or unsupported samples suppress it.
- **AVR frame is dropped:** inspect `dropped_frames` in a debugger and verify worst-case formatted frame length. Do not increase the buffer without measuring SRAM headroom on the target.
- **Simulator appears:** the persistent `SIMULATED DATA` badge means measurements are synthetic. Stop it before connecting physical hardware.
- **Dashboard unavailable:** start `emsl-gateway` and load `http://127.0.0.1:8765/`; the static UI and `/assets/` route are served by that process.
