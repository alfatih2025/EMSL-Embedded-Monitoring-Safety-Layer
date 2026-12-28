# Installation and run guide

## Gateway

Use Python 3.11 or later. From the repository root:

```bash
python -m venv .venv
. .venv/bin/activate                 # Windows: .venv\Scripts\activate
python -m pip install -e '.[dev]'
emsl-gateway
```

The default gateway is `http://127.0.0.1:8765`; interactive API docs are at `/api/docs`. Data is stored in `~/.emsl/emsl.sqlite`. Set `EMSL_DB_PATH` or pass `--db PATH` to choose another local SQLite file. The CLI refuses non-loopback bind addresses.

For simulated data, open the dashboard and start a scenario, or call `POST /api/simulator/start` with `{"scenario":"healthy","interval_ms":1000}`. Simulator frames always carry `simulated: true`.

## Firmware

Firmware projects use PlatformIO Core 6.x and the environments pinned in each adapter's `platformio.ini`. Install PlatformIO separately, then run, for example, `pio run -d firmware/esp32`, `pio run -d firmware/avr`, or `pio run -d firmware/rp2040`. USB upload and monitor require the exact board and operating-system serial permissions. Toolchain/platform versions may need network access on first build.

No physical board, PlatformIO, Arduino CLI, or Cargo was available in the source implementation environment. Firmware/Rust sources are therefore not represented as compile-tested.
