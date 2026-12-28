# Phase 5 — Diagnostics Engine

**Primary agent:** Codex  
**Supporting agent:** GitHub Copilot for rule tests and explanatory UI

## Objective
Add transparent, evidence-based diagnostics for memory and runtime behavior. Avoid overclaiming.

## Initial rules
- Low free-memory threshold (configurable).
- Sustained downward free-heap trend.
- Largest-block degradation relative to total free heap, where supported.
- Repeated reset/reconnect events.
- Stale telemetry.
- Stack watermark warning only when valid platform measurement exists.

## Prompt for Codex
Implement a deterministic diagnostics engine as a separate package. It must consume normalized telemetry and capability metadata, produce findings with severity, evidence, confidence, time window, and recommended investigation steps.

Rules:
1. Low free heap: configurable threshold and optional board-specific baseline.
2. Possible leak pattern: sustained negative free-heap trend over a defined window with enough samples; exclude startup warm-up and known reset boundaries.
3. Fragmentation indicator: compare total free heap with largest free block only when both metrics have compatible allocator semantics. Clearly label the result as a heuristic, not a universal fragmentation percentage.
4. Stack warning: only when a valid stack watermark/limit is supplied by the adapter.
5. Repeated reset/reconnect and stale data warnings.
6. Suppress rules when required metrics are unsupported, unavailable, stale, or insufficient.
7. Include evidence values, observation window, threshold, confidence, and caveats.
8. Do not call a trend a confirmed memory leak. Use “possible leak pattern”.
9. Make thresholds configurable and test boundary behavior.
10. Keep rule evaluation bounded and efficient.

Define a stable diagnostic JSON model and tests using deterministic fixtures: healthy, slow decline, abrupt reset, noisy readings, unsupported metric, missing samples, and recovery.

## Prompt for GitHub Copilot
Build the diagnostics UI to display severity, title, plain-language explanation, evidence, confidence, time window, and recommended investigation. Add tests that ensure unsupported metrics never create false alerts and that “possible leak pattern” is not rendered as a confirmed leak.

## Acceptance criteria
- [ ] Diagnostics engine is independent of UI and transport.
- [ ] Findings contain evidence and caveats.
- [ ] Rules handle missing/stale/unsupported data.
- [ ] Trend alerts are cautious and not presented as proof.
- [ ] Deterministic tests cover normal and edge cases.
