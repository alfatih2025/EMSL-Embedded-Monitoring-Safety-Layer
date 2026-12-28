# Phase 9 — Optimization Advisor, Stress Testing & Release Hardening

**Primary agent:** Codex  
**Supporting agent:** GitHub Copilot for test matrix, docs, and release review

## Objective
Deliver a reliable developer preview with measured overhead, repeatable tests, exportable sessions, and cautious optimization recommendations.

## Scope
- Optimization Advisor.
- Stress/load test scenarios.
- Long-running stability tests.
- Protocol and gateway hardening.
- Documentation, packaging, release checklist.
- No unsupported claims of universal safety.

## Prompt for Codex
Complete EMSL's developer-preview hardening. Read all phase documents and review current implementation before making changes. Prioritize correctness, reproducibility, and transparent limitations over adding many features.

Implement:
1. Optimization Advisor that maps diagnostic evidence to explainable recommendations.
2. Recommendations must include evidence, confidence, scope, and a “verify before changing” note.
3. Never recommend changing code based on a single noisy sample.
4. Add configurable stress scenarios for repeated sampling, buffer load, reconnects, and long-running telemetry. Avoid destructive tests or unsafe electrical/hardware actions.
5. Add long-run tests and soak-test instructions for each supported board.
6. Measure EMSL firmware overhead: static RAM, flash, dynamic heap impact, CPU sampling cost, serial bandwidth, and sampling interval.
7. Add export/import for monitoring sessions using a documented format.
8. Add gateway resilience tests: malformed frames, oversized frames, disconnect/reconnect, sequence gaps, stale telemetry, and database recovery.
9. Add dashboard tests for all device and metric states.
10. Add release docs: installation, supported boards, limitations, troubleshooting, protocol, adapter authoring, and contribution guide.
11. Produce a support matrix separating simulated, compile-tested, and hardware-tested status.
12. Add a release checklist and versioning policy.

Advisor examples:
- Sustained decline in free heap: inspect object lifecycle and repeated allocations.
- Low largest-free-block relative to free heap: inspect allocation sizes and fragmentation risk.
- High stack watermark consumption: inspect task stack sizing and call depth.
- High telemetry overhead: increase sampling interval or disable optional fields.

Do not claim that EMSL automatically fixes firmware. Do not claim a suspected leak is confirmed. Include a reproducible benchmark report with hardware, framework, compiler, build flags, and test conditions.

## Prompt for GitHub Copilot
Perform a release-readiness review. Identify misleading metric labels, accessibility issues, untested state combinations, weak error handling, dependency risks, and documentation gaps. Add focused tests and fixes. Do not introduce large new features.

## Acceptance criteria
- [ ] Advisor recommendations are evidence-based and cautious.
- [ ] Stress and soak tests are documented and repeatable.
- [ ] Firmware/gateway/dashboard test suites pass.
- [ ] Overhead is measured for each hardware-tested adapter.
- [ ] Export/import works and is versioned.
- [ ] Support matrix is honest and current.
- [ ] Installation and troubleshooting docs are complete.
- [ ] Release notes state known limitations.
