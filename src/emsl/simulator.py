"""Deterministic synthetic protocol stream for fixture and gateway development."""
from __future__ import annotations
import argparse, json, time, uuid

def frames(scenario:str="healthy",interval_ms:int=1000,count:int|None=None):
    if scenario not in {"healthy","leak","noisy","reconnect"}: raise ValueError("unknown simulator scenario")
    sid="S-"+uuid.uuid4().hex[:10]; did="sim-esp32"; seq=0; heap=172000; minimum=heap; start=time.monotonic()
    yield {"protocol_version":"1.0","type":"hello","device_id":did,"session_id":sid,"sequence":0,"uptime_ms":0,"sampling_interval_ms":interval_ms,"platform":{"vendor":"Espressif","mcu":"ESP32","board":"ESP32 DevKit V1","architecture":"Xtensa","framework":"Arduino-ESP32","firmware_version":"sim-0.1.0"},"capabilities":{"memory":{"free_heap":"supported","heap_min":"supported","largest_block":"supported"},"cpu":{"frequency":"supported","cores":"supported","utilization":"unsupported"}},"simulated":True}
    emitted=0
    while count is None or emitted<count:
        seq+=1; elapsed=int((time.monotonic()-start)*1000)
        if scenario=="leak": heap-=max(1,int(interval_ms*.19))
        elif scenario=="noisy": heap+=-150 if seq%2 else 150
        elif scenario=="reconnect" and seq%15==0: heap=172000
        heap=max(6000,heap); minimum=min(heap,minimum)
        yield {"protocol_version":"1.0","type":"telemetry","device_id":did,"session_id":sid,"sequence":seq,"uptime_ms":elapsed,"timestamp_ms":int(time.time()*1000),"sampling_interval_ms":interval_ms,"metrics":{"memory":{"free_heap_bytes":heap,"minimum_free_heap_bytes":minimum,"largest_free_block_bytes":int(heap*.72)},"cpu":{"frequency_hz":240000000,"core_count":2,"utilization_percent":None}},"simulated":True}
        emitted+=1
        if count is None: time.sleep(interval_ms/1000)

def main()->None:
    p=argparse.ArgumentParser(description="Emit labeled EMSL v1 simulated frames");p.add_argument("--scenario",choices=["healthy","leak","noisy","reconnect"],default="healthy");p.add_argument("--interval-ms",type=int,default=1000);p.add_argument("--count",type=int,default=None);a=p.parse_args()
    if a.interval_ms<250 or a.interval_ms>3600000: p.error("interval must be between 250 and 3600000 ms")
    for frame in frames(a.scenario,a.interval_ms,a.count): print(json.dumps(frame,separators=(",",":")),flush=True)
if __name__=="__main__": main()
