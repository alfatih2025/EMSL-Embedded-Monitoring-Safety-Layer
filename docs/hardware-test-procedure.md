# Hardware test procedure

For each exact support-matrix row, record board revision, USB bridge, OS, firmware commit, compiler/framework versions, and test date.

1. Build and record baseline application and EMSL-enabled flash/static RAM usage with identical flags.
2. Flash the adapter. Confirm a single hello frame follows reset and periodic samples use monotonic sequence and uptime.
3. Verify capability manifest, identity, units, null-versus-zero behavior, and actual metric source against the board API.
4. Capture at least 10 minutes at the default sampling interval. Confirm no oversized/dropped frames, sequence discontinuities, unexpected reset, or stale transition while connected.
5. Disconnect/reconnect USB and reset the board. Confirm gateway transport lifecycle, new session behavior, and event recording.
6. Measure heap/stack/SRAM and serialization overhead using the procedure in `overhead-measurement.md`; attach raw logs and linker map.
7. Mark the board hardware-tested only after this procedure passes. A simulator run or compile alone does not qualify.

Do not perform electrical stress tests, short circuits, over-voltage, or destructive fault injection.
