"""Explainable, cautious optimization recommendations from diagnostic evidence."""
from typing import Any

RECOMMENDATIONS={
 "memory.possible_leak_pattern":("Review repeated allocations and object lifetimes; compare a repeatable workload before changing code.","A falling free-heap trend is not proof of a leak."),
 "memory.low_free_heap":("Check workload peak allocations and board-specific memory headroom; verify with a controlled capture.","Threshold is configurable and board-dependent."),
 "memory.largest_block_degradation":("Inspect allocation sizes and largest-block trend; test the actual allocation size before changing allocator behavior.","This is a fragmentation-risk heuristic only when allocator semantics match."),
 "memory.stack_watermark_high":("Review call depth and task stack sizing using the adapter's documented watermark method.","Applies only to the measured task and supplied stack limit."),
 "runtime.repeated_reconnect":("Compare gateway reconnect timestamps with device reset reason and power/network evidence.","Reconnect events alone do not identify the cause."),
 "telemetry.stale":("Check transport health and sample timing; confirm device and gateway clocks separately.","Freshness uses gateway receive time."),
}
def advise(findings:list[dict])->list[dict]:
    out=[]
    for f in findings:
        item=RECOMMENDATIONS.get(f.get("id"))
        if not item: continue
        out.append({"finding_id":f["id"],"recommendation":item[0],"evidence":f.get("evidence",[]),"confidence":f.get("confidence","low"),"scope":"investigation suggestion","verify_before_changing":True,"caveat":item[1]})
    return out
