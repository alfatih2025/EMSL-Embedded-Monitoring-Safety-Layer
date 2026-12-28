"""SQLite session persistence and versioned export/import."""
from __future__ import annotations
import csv, io, json, sqlite3, threading, uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from .protocol import validate_frame

EXPORT_VERSION="1.0"
class Store:
    def __init__(self,path:str|Path="~/.emsl/emsl.sqlite"):
        self.path=Path(path).expanduser(); self.path.parent.mkdir(parents=True,exist_ok=True); self.lock=threading.RLock(); self.db=sqlite3.connect(self.path,check_same_thread=False); self.db.row_factory=sqlite3.Row
        with self.lock:
            self.db.execute("PRAGMA journal_mode=WAL")
            self.db.executescript("""CREATE TABLE IF NOT EXISTS sessions(session_id TEXT PRIMARY KEY,device_id TEXT NOT NULL,platform_json TEXT NOT NULL,capabilities_json TEXT NOT NULL,source TEXT NOT NULL,started_at TEXT NOT NULL,ended_at TEXT,status TEXT NOT NULL);CREATE TABLE IF NOT EXISTS samples(id INTEGER PRIMARY KEY AUTOINCREMENT,session_id TEXT NOT NULL,sequence INTEGER NOT NULL,received_at REAL NOT NULL,uptime_ms INTEGER NOT NULL,frame_json TEXT NOT NULL,FOREIGN KEY(session_id) REFERENCES sessions(session_id));CREATE INDEX IF NOT EXISTS samples_session_time ON samples(session_id,received_at);CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY AUTOINCREMENT,session_id TEXT,device_id TEXT,type TEXT NOT NULL,received_at REAL NOT NULL,detail_json TEXT NOT NULL);""")
            self.db.commit()
    def start_session(self,frame:dict,source:str)->str:
        sid=frame["session_id"]
        with self.lock:
            self.db.execute("INSERT OR REPLACE INTO sessions VALUES(?,?,?,?,?,?,NULL,'connected')",(sid,frame["device_id"],json.dumps(frame.get("platform",{})),json.dumps(frame.get("capabilities",{})),source,datetime.now(timezone.utc).isoformat())); self.db.commit()
        return sid
    def ensure_session(self,frame:dict,source:str="serial")->None:
        with self.lock:
            found=self.db.execute("SELECT 1 FROM sessions WHERE session_id=?",(frame["session_id"],)).fetchone()
        if not found: self.start_session({**frame,"platform":{},"capabilities":{}},source)
    def finish_session(self,sid:str,status:str="disconnected")->None:
        with self.lock: self.db.execute("UPDATE sessions SET ended_at=?,status=? WHERE session_id=?",(datetime.now(timezone.utc).isoformat(),status,sid)); self.db.commit()
    def add_sample(self,frame:dict,received_at:float)->None:
        self.ensure_session(frame,"simulated" if frame.get("simulated") else "serial")
        with self.lock:
            self.db.execute("INSERT INTO samples(session_id,sequence,received_at,uptime_ms,frame_json) VALUES(?,?,?,?,?)",(frame["session_id"],frame["sequence"],received_at,frame["uptime_ms"],json.dumps(frame,separators=(",",":")))); self.db.commit()
    def add_event(self,sid:str|None,did:str|None,kind:str,detail:dict)->None:
        with self.lock: self.db.execute("INSERT INTO events(session_id,device_id,type,received_at,detail_json) VALUES(?,?,?,?,?)",(sid,did,kind,__import__("time").time(),json.dumps(detail))); self.db.commit()
    def sessions(self)->list[dict]:
        with self.lock: rows=self.db.execute("SELECT s.*,COUNT(p.id) sample_count FROM sessions s LEFT JOIN samples p USING(session_id) GROUP BY s.session_id ORDER BY started_at DESC").fetchall()
        return [{**dict(r),"platform":json.loads(r["platform_json"]),"capabilities":json.loads(r["capabilities_json"])} for r in rows]
    def session(self,sid:str)->dict|None: return next((s for s in self.sessions() if s["session_id"]==sid),None)
    def samples(self,sid:str,limit:int=1000)->list[dict]:
        with self.lock: rows=self.db.execute("SELECT received_at,frame_json FROM samples WHERE session_id=? ORDER BY id DESC LIMIT ?",(sid,max(1,min(limit,10000)))).fetchall()
        return [{"received_at":r["received_at"],**json.loads(r["frame_json"])} for r in reversed(rows)]
    def events(self,sid:str|None=None,limit:int=200)->list[dict]:
        with self.lock:
            rows=self.db.execute("SELECT * FROM events WHERE (? IS NULL OR session_id=?) ORDER BY id DESC LIMIT ?",(sid,sid,limit)).fetchall()
        return [{**dict(r),"detail":json.loads(r["detail_json"])} for r in reversed(rows)]
    def export_session(self,sid:str,fmt:str="json")->str:
        session=self.session(sid)
        if not session: raise KeyError(sid)
        samples=self.samples(sid,10000)
        if fmt=="json": return json.dumps({"format":"emsl-session","format_version":EXPORT_VERSION,"session":session,"samples":samples},indent=2)+"\n"
        if fmt!="csv": raise ValueError("format must be json or csv")
        out=io.StringIO(); writer=csv.writer(out); writer.writerow(["received_at","device_id","session_id","sequence","uptime_ms","simulated","memory.free_heap_bytes","memory.minimum_free_heap_bytes","memory.largest_free_block_bytes","cpu.frequency_hz","cpu.utilization_percent"])
        for f in samples:
            m=f.get("metrics",{}); mem=m.get("memory",{}); cpu=m.get("cpu",{}); writer.writerow([f["received_at"],f["device_id"],f["session_id"],f["sequence"],f["uptime_ms"],f.get("simulated",False),mem.get("free_heap_bytes"),mem.get("minimum_free_heap_bytes"),mem.get("largest_free_block_bytes"),cpu.get("frequency_hz"),cpu.get("utilization_percent")])
        return out.getvalue()
    def import_session(self,data:dict)->str:
        if data.get("format")!="emsl-session" or data.get("format_version")!=EXPORT_VERSION: raise ValueError("unsupported EMSL session export version")
        s=data.get("session",{}); samples=data.get("samples",[])
        if not isinstance(samples,list) or len(samples)>10000: raise ValueError("session export must contain at most 10000 samples")
        for frame in samples:
            clean={k:v for k,v in frame.items() if k!="received_at"}; validate_frame(clean)
            if frame.get("session_id")!=s.get("session_id"): raise ValueError("sample session_id does not match export session")
        with self.lock:
            if self.db.execute("SELECT 1 FROM sessions WHERE session_id=?",(s.get("session_id"),)).fetchone(): raise ValueError("session already exists")
        base={"session_id":s["session_id"],"device_id":s["device_id"],"platform":s.get("platform",{}),"capabilities":s.get("capabilities",{})}
        self.start_session(base,"imported")
        for frame in samples: self.add_sample({k:v for k,v in frame.items() if k!="received_at"},float(frame.get("received_at",0)))
        return s["session_id"]
    def close(self)->None:
        with self.lock: self.db.close()
