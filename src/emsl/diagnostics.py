"""Deterministic, capability-aware diagnostics for normalized telemetry."""
from __future__ import annotations
from collections import deque
from datetime import datetime, timezone
from typing import Any

def _finding(rule:str,severity:str,title:str,message:str,evidence:list[dict],confidence:str,caveat:str,window:str,threshold:Any=None)->dict:
    return {"id":rule,"severity":severity,"title":title,"message":message,"evidence":evidence,"confidence":confidence,"caveat":caveat,"window":window,"threshold":threshold,"created_at":datetime.now(timezone.utc).isoformat()}

class Diagnostics:
    def __init__(self,*,low_heap_bytes:int=12000,trend_window:int=12,min_trend_samples:int=8,min_decline_bytes:int=1024,largest_block_ratio:float=.35,stale_after_seconds:float=8):
        self.low_heap_bytes=low_heap_bytes; self.trend_window=trend_window; self.min_trend_samples=min_trend_samples; self.min_decline_bytes=min_decline_bytes; self.largest_block_ratio=largest_block_ratio; self.stale_after_seconds=stale_after_seconds; self._heap:dict[str,deque]= {}; self._resets:dict[str,int]={}
    def reset(self,device_id:str)->None: self._heap.pop(device_id,None); self._resets[device_id]=self._resets.get(device_id,0)+1
    def evaluate(self,frame:dict,*,received_at:float|None=None,events:list[dict]|None=None)->list[dict]:
        if frame.get("type")!="telemetry": return []
        did=frame["device_id"]; metrics=frame.get("metrics",{}); memory=metrics.get("memory",{}); caps=frame.get("capabilities",{}); results=[]; seq=frame.get("sequence")
        heap=memory.get("free_heap_bytes"); state=caps.get("memory.free_heap_bytes"); supported=state=="supported" or (state not in {"unsupported","disabled","unavailable"} and isinstance(heap,(int,float)))
        if supported and isinstance(heap,(int,float)):
            q=self._heap.setdefault(did,deque(maxlen=self.trend_window)); q.append({"sequence":seq,"uptime_ms":frame.get("uptime_ms"),"value":int(heap)})
            if heap<self.low_heap_bytes: results.append(_finding("memory.low_free_heap","warning","Low free heap",f"Free heap is {int(heap)} bytes, below the configured threshold.",[q[-1]],"high","Threshold is project-specific and does not establish an imminent failure.","current sample",self.low_heap_bytes))
            if len(q)>=self.min_trend_samples:
                decline=q[0]["value"]-q[-1]["value"]
                if decline>=self.min_decline_bytes:
                    results.append(_finding("memory.possible_leak_pattern","warning","Possible leak pattern",f"Free heap declined by {decline} bytes across {len(q)} samples.",list(q),"moderate","A downward trend can result from workload changes, fragmentation, caching, or normal initialization. This is not proof of a leak.",f"{len(q)} samples",self.min_decline_bytes))
        elif caps.get("memory.free_heap_bytes") not in ("unsupported","disabled"):
            results.append(_finding("memory.free_heap_unavailable","info","Free heap unavailable","The adapter declared free heap supported but did not provide a numeric sample.",[],"low","No value was converted to zero.","current sample"))
        largest=memory.get("largest_free_block_bytes")
        if isinstance(heap,(int,float)) and isinstance(largest,(int,float)) and heap>0 and caps.get("memory.largest_free_block_bytes")=="supported":
            ratio=largest/heap
            if ratio<self.largest_block_ratio:
                results.append(_finding("memory.largest_block_degradation","warning","Largest free block is small relative to free heap",f"Largest free block is {largest} bytes ({ratio:.0%} of total free heap).",[{"free_heap_bytes":heap,"largest_free_block_bytes":largest,"ratio":ratio}],"moderate","Allocator semantics must be compatible. This is a fragmentation-risk heuristic, not a universal fragmentation percentage.","current sample",self.largest_block_ratio))
        stack=memory.get("stack_high_water_mark_bytes"); stack_limit=memory.get("stack_limit_bytes")
        if caps.get("memory.stack_high_water_mark_bytes")=="supported" and isinstance(stack,(int,float)) and isinstance(stack_limit,(int,float)) and stack_limit>0 and stack/stack_limit>=.8:
            results.append(_finding("memory.stack_watermark_high","warning","Stack watermark is high",f"Reported stack usage is {stack/stack_limit:.0%} of the supplied limit.",[{"stack_high_water_mark_bytes":stack,"stack_limit_bytes":stack_limit}],"moderate","Valid only for the task and method identified by the adapter.","current sample",.8))
        reset_count=self._resets.get(did,0); reconnect_count=sum(1 for e in (events or []) if e.get("type") in {"reset","reconnect"} and e.get("device_id")==did)
        if reset_count+reconnect_count>=3: results.append(_finding("runtime.repeated_reconnect","warning","Repeated resets or reconnects",f"Observed {reset_count+reconnect_count} reset/reconnect events.",events or [],"moderate","Transport reconnects and device resets are distinct and should be correlated with device logs.","current session",3))
        if received_at is not None:
            age=max(0.0,__import__("time").time()-received_at)
            if age>self.stale_after_seconds: results.append(_finding("telemetry.stale","warning","Telemetry is stale",f"Last sample is {age:.1f} seconds old.",[{"age_seconds":age}],"high","Gateway receive time is used; device time is not trusted for freshness.","current connection",self.stale_after_seconds))
        return results
