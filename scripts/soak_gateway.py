"""Non-destructive simulator-backed soak check against a running local gateway."""
from __future__ import annotations
import argparse,json,time,urllib.request

BASE="http://127.0.0.1:8765"
def request(path:str,body:dict|None=None)->dict:
    data=json.dumps(body).encode() if body is not None else None
    req=urllib.request.Request(BASE+path,data=data,headers={"Content-Type":"application/json"} if data else {})
    with urllib.request.urlopen(req,timeout=4) as res:return json.load(res)
def run(duration:int,interval:int)->dict:
    started=False
    try:
        request("/api/simulator/start",{"scenario":"healthy","interval_ms":interval});started=True
        time.sleep(duration)
        sessions=request("/api/sessions")["sessions"]
        sim=next((s for s in sessions if s["source"]=="simulated" and s["status"]=="connected"),None)
        if not sim:raise RuntimeError("no active simulator session found")
        samples=request(f"/api/sessions/{sim['session_id']}/samples?limit=10000")["samples"]
        seq=[s["sequence"] for s in samples]
        if not samples or any(not s.get("simulated") for s in samples):raise RuntimeError("missing or unlabeled simulator sample")
        if any(b<=a for a,b in zip(seq,seq[1:])):raise RuntimeError("sequence is not strictly increasing")
        return {"duration_seconds":duration,"interval_ms":interval,"samples":len(samples),"first_sequence":seq[0],"last_sequence":seq[-1],"simulated":True,"status":"passed"}
    finally:
        if started:
            try:request("/api/simulator/stop",{})
            except Exception:pass
def main()->None:
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--duration-seconds",type=int,default=60);p.add_argument("--interval-ms",type=int,default=1000);a=p.parse_args()
    if a.duration_seconds<5 or a.duration_seconds>86400:p.error("duration must be 5..86400 seconds")
    if a.interval_ms<250 or a.interval_ms>3600000:p.error("interval must be 250..3600000 ms")
    print(json.dumps(run(a.duration_seconds,a.interval_ms),indent=2))
if __name__=="__main__":main()
