# Security policy

EMSL is a local developer preview. The gateway binds to loopback by default and exposes no remote firmware flashing or arbitrary command execution endpoint. Do not expose it to an untrusted network. Session exports contain device identifiers, metric values, timestamps, and session metadata; review them before sharing.

For a vulnerability report, contact repository maintainers privately using the contact method on the repository profile. Include the affected commit/version, reproducible steps, platform, and impact. Do not publish private telemetry or credentials in an issue.
