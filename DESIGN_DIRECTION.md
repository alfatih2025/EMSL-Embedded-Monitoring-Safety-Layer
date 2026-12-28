# EMSL Dashboard — Design Direction

## Creative direction: “Field Instrument / Living Lab”

Do not use the familiar dark navy + electric blue + purple SaaS dashboard, neon cyberpunk styling, glassmorphism, or a wall of identical metric cards.

Design EMSL as a calm, tactile instrument panel that feels like a well-made field notebook combined with a contemporary scientific publication. It should feel human, thoughtful, precise, and slightly editorial—not like a generic admin template.

### Visual references and principles

Use these as inspiration, not as templates to copy:

- Michelin Design System dashboard principles: clear visual hierarchy, restrained color, readable charts, and predictable scanning patterns. https://designsystem.michelin.com/data-visualization/design-guidelines/principles-of-a-dashboard
- Refero dashboard styles: editorial analytics and warm-paper visual directions. https://styles.refero.design/ai-agents/dashboard-design-prompts
- Databricks dashboard design: neutral surfaces, purposeful accents, and accessible chart palettes. https://www.databricks.com/blog/design-beautiful-dashboards-aibi
- Research review on data visualization and human-centered color choices. https://www.frontiersin.org/journals/communication/articles/10.3389/fcomm.2025.1605655/full

## Palette

A distinctive “botanical lab” palette:

| Token | Hex | Role |
|---|---|---|
| `canvas` | `#F1F0E8` | Warm paper background |
| `surface` | `#FAF9F4` | Main panels |
| `surface-muted` | `#E6E8DC` | Secondary surfaces |
| `ink` | `#26352D` | Primary text |
| `ink-muted` | `#69756A` | Secondary text |
| `forest` | `#315B45` | Main brand / healthy state |
| `moss` | `#87966A` | Secondary data series |
| `citrus` | `#D4E36B` | Small, high-value highlight |
| `clay` | `#C8795A` | Warning / warm accent |
| `brick` | `#A94E43` | Critical state |
| `line` | `#D7D8CC` | Dividers and chart grids |

Use semantic color consistently. Never rely on color alone to communicate state; pair it with labels and icons/text.

## Typography

- Display/headings: a restrained editorial serif such as `DM Serif Display` or `Fraunces` (use a sensible system fallback).
- UI/body/data: `Inter`, `DM Sans`, or system sans-serif.
- Numeric readouts: tabular numerals (`font-variant-numeric: tabular-nums`).
- Use large, confident typography for the selected device and key status; avoid tiny labels and excessive uppercase.

## Layout concept

### Navigation
- Left rail on desktop, compact bottom navigation or drawer on mobile.
- Brand mark and wordmark: `emsl / field instruments`.
- Main sections: Overview, Memory, Processor, Diagnostics, Devices, Sessions, Settings.
- Keep device connection state visible at all times.

### Overview page
- Editorial top area: “Good morning / Device observatory” is optional; prefer functional copy such as “Device observatory”.
- Large selected-device identity panel with board name, MCU, connection method, firmware version, and last-seen time.
- A single prominent “Memory condition” narrative panel, not a grid of eight KPI cards.
- One wide timeline showing Free Heap / SRAM over time, with event annotations.
- A compact processor strip showing supported CPU metrics only.
- A right-side “Field notes” panel for diagnostic observations and measurement caveats.
- Recent events presented as a readable chronological log.

### Memory page
- Show memory regions separately: SRAM, heap, stack, flash, PSRAM, or other regions only when adapter reports them.
- Distinguish physical memory capacity from usable heap and currently free heap.
- Show total free heap and largest free block together when supported.
- Show fragmentation indicator only when the adapter provides sufficient allocator information; label any derived estimate clearly.
- Include sampling interval, data freshness, and measurement source.

### Processor page
- Separate CPU clock/frequency from utilization.
- Utilization must be `unsupported` unless measured with a valid platform-specific method.
- Show core count, task/thread metrics, and runtime only when available.
- Never infer utilization from frequency.

### Diagnostics page
- Severity labels: Informational, Watch, Warning, Critical.
- Every finding includes evidence, confidence, likely causes, and suggested investigation.
- Trend-based suspected leak must be called “possible leak pattern”, not confirmed leak.
- Provide a “why am I seeing this?” explanation.

## Interaction and motion

- Subtle transitions only (150–220 ms); no animated backgrounds, glowing borders, or perpetual motion.
- Charts should support hover/focus tooltips, keyboard navigation where practical, and clear units.
- Include loading, disconnected, stale-data, unsupported-metric, empty, and error states.
- Use responsive layouts, visible focus states, accessible contrast, and reduced-motion support.
- Provide a demo mode with clearly labeled simulated data. Never mix simulated and live data without a persistent badge.

## Chart language

- Use line charts for time series, stacked bars only for meaningful composition, and small sparklines for context.
- Add event markers for reconnects, resets, firmware uploads, and diagnostic events.
- Avoid gauges/dials unless a threshold-based operational decision genuinely benefits from one.
- Always label units and explain whether values are instantaneous, minimum-since-boot, maximum, or derived.

## Voice and microcopy

Prefer concise, plain-language explanations:
- “Free heap is trending down across the last 20 minutes.”
- “Largest available block is smaller than the requested allocation.”
- “CPU utilization is not exposed by this adapter.”
Avoid false certainty:
- Do not say “Memory leak detected” based only on falling free heap.
- Say “Possible leak pattern — investigate allocation and release behavior.”

## Design implementation prompt

Build a polished, responsive dashboard following this art direction. It must look like a botanical field instrument / editorial lab notebook, not a generic SaaS admin panel. Use the palette and typography above, strong whitespace, varied but consistent layouts, readable data visualizations, clear units, accessible states, and thoughtful empty/disconnected states. Use realistic demo data only when visibly marked as simulated. Do not invent live device telemetry.
