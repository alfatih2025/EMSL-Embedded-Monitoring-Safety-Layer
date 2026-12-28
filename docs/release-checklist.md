# Developer-preview release checklist

- [ ] Gateway package builds and installs in a clean Python 3.11+ environment.
- [ ] Protocol fixture, framing, storage, diagnostics, API, dashboard-state, and resilience tests pass.
- [ ] Each firmware target builds with its pinned PlatformIO platform; raw build logs are attached.
- [ ] Physical board testing is recorded separately from compile testing.
- [ ] Firmware overhead report contains measurements or explicitly says not measured.
- [ ] Support matrix, protocol, adapter guide, troubleshooting, installation, and known limitations match the release.
- [ ] Simulator data has persistent labeling and is not mixed into live sessions.
- [ ] Gateway defaults to loopback and has no remote control/flash API.
- [ ] Session JSON export/import round-trip and CSV export are checked.
- [ ] Version/changelog and release notes are updated.
- [ ] No suspected leak is described as confirmed; no unsupported metric is shown as zero.

## Versioning

Use semantic versioning for the gateway package. Protocol changes that remove/rename fields or change semantics require a new protocol major version. Compatible additive fields require a schema/minor compatibility decision and updated fixtures. Adapter support labels include exact board and build/hardware status.
