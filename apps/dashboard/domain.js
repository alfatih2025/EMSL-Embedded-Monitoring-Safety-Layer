export function metricState(capability, value) {
  if (capability === 'unsupported') return { state: 'unsupported', value: 'Not exposed by this adapter' };
  if (capability === 'disabled') return { state: 'disabled', value: 'Disabled by configuration' };
  if (capability === 'unavailable') return { state: 'unavailable', value: 'Temporarily unavailable' };
  if (capability === 'supported' && typeof value === 'number' && Number.isFinite(value)) return { state: 'supported', value };
  if (value === null) return { state: 'no-sample', value: 'No sample' };
  return { state: 'unknown', value: 'Capability not declared' };
}
export function connectionState(device, now = Date.now() / 1000, staleAfter = 8) {
  if (!device) return 'disconnected';
  if (device.state === 'stale' || now - Number(device.last_received_at || 0) > staleAfter) return 'stale';
  return 'connected';
}
export function isSimulated(frame) { return frame?.simulated === true || frame?.source === 'simulated'; }
export function memoryNarrative(findings = []) {
  const ids = new Set(findings.map((x) => x.id));
  if (ids.has('memory.possible_leak_pattern')) return 'Possible leak pattern — investigate the workload and allocation lifecycle.';
  if (ids.has('memory.low_free_heap')) return 'Free heap is below the configured threshold.';
  if (ids.has('memory.largest_block_degradation')) return 'The largest free block is small relative to total free heap.';
  return 'No configured memory warning is active for the latest sample.';
}
