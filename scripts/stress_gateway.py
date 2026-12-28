"""Safe host-only framing, persistence, repeated-sampling, and reconnect stress scenario."""
from __future__ import annotations
import argparse, json, tempfile, time
from pathlib import Path
from emsl.protocol import FrameBuffer, ProtocolError, encode_frame, validate_frame
from emsl.simulator import frames
from emsl.storage import Store

def run(count:int)->dict:
    hello,sample=list(frames(count=1)); started=time.perf_counter(); rejected=0; written=0
    with tempfile.TemporaryDirectory(prefix="emsl-stress-") as temp:
        store=Store(Path(temp)/"stress.sqlite")
        for session_index in range(4):
            session={**hello,"session_id":f"stress-{session_index}"};store.start_session(session,"simulated")
            framer=FrameBuffer(); prior=0
            per_session=max(1,count//4)+(1 if session_index<count%4 else 0)
            for i in range(per_session):
                frame={**sample,"session_id":session["session_id"],"sequence":i+1,"uptime_ms":(i+1)*1000}
                wire=encode_frame(frame); chunks=[wire[n:n+31] for n in range(0,len(wire),31)]
                lines=[]
                for chunk in chunks: lines.extend(framer.feed(chunk))
                if len(lines)!=1: raise AssertionError("bounded line framing lost or duplicated a frame")
                decoded=validate_frame(lines[0]);store.add_sample(decoded,time.time());written+=1
                if decoded["sequence"]<=prior: raise AssertionError("sequence did not increase within session")
                prior=decoded["sequence"]
            for bad in (b"{bad json}\n",b"x"*600+b"\n"):
                invalid_framer=FrameBuffer();lines=invalid_framer.feed(bad);rejected+=invalid_framer.dropped
                try:
                    for line in lines: validate_frame(line)
                except ProtocolError: rejected+=1
        sessions=store.sessions();actual=sum(s["sample_count"] for s in sessions);store.close()
        if actual!=written or len(sessions)!=4: raise AssertionError("SQLite sample/session count mismatch")
    return {"samples_written":written,"sessions":4,"malformed_or_oversized_rejections":rejected,"elapsed_seconds":round(time.perf_counter()-started,3),"samples_per_second":round(written/max(.001,time.perf_counter()-started),1)}

def main()->None:
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--count",type=int,default=4000);a=p.parse_args()
    if a.count<4 or a.count>100000:p.error("count must be between 4 and 100000")
    print(json.dumps(run(a.count),indent=2))
if __name__=="__main__":main()
