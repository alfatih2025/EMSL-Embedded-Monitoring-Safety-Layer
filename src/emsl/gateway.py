"""Loopback-only FastAPI gateway for USB serial, simulator, sessions, and WebSocket telemetry."""
from __future__ import annotations
import argparse, asyncio, json, logging, os, re, threading, time, uuid
from contextlib import redirect_stdout, redirect_stderr
import io
from pathlib import Path
from typing import Any
import serial
try:
    with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
        from serial.tools import list_ports
except ImportError:  # Termux/Android and some POSIX ports need a native-device fallback.
    list_ports=None
from starlette.applications import Starlette
from starlette.exceptions import HTTPException
from starlette.requests import Request
from starlette.responses import FileResponse, JSONResponse, PlainTextResponse
from starlette.routing import Mount, Route, WebSocketRoute
from starlette.staticfiles import StaticFiles
from starlette.websockets import WebSocket, WebSocketDisconnect
from contextlib import asynccontextmanager
import uvicorn
from . import MAX_FRAME_BYTES, __version__
from .advisor import advise
from .diagnostics import Diagnostics
from .protocol import FrameBuffer, ProtocolError, flatten_capabilities, validate_capability_values, validate_frame
from .storage import Store

log=logging.getLogger("emsl.gateway")
ROOT=Path(__file__).resolve().parents[2]
class Gateway:
    def __init__(self,store:Store|None=None):
        self.store=store or Store(os.getenv("EMSL_DB_PATH","~/.emsl/emsl.sqlite")); self.diag=Diagnostics(); self.loop:asyncio.AbstractEventLoop|None=None; self.queues:set[asyncio.Queue]=set(); self.hellos={}; self.current={}; self.findings={}; self.port=None; self.serial_thread=None; self.stop_event=threading.Event(); self.sim_task=None; self.stale_task=None; self.stale_devices=set(); self.source="offline"; self._seq={}
    async def publish(self,event:dict)->None:
        dead=[]
        for q in tuple(self.queues):
            try: q.put_nowait(event)
            except asyncio.QueueFull:
                try: q.get_nowait(); q.put_nowait(event)
                except Exception: dead.append(q)
        for q in dead: self.queues.discard(q)
    async def ingest(self,raw:bytes|str|dict,source:str="serial",transport_port:str|None=None)->dict:
        frame=validate_frame(raw); now=time.time(); kind=frame["type"]; did=frame["device_id"]
        if source=="serial" and transport_port and did.endswith(("-unknown","-unconfigured","-no-unique-id")):
            safe_port=re.sub(r"[^A-Za-z0-9_.-]","_",transport_port.strip("/"))
            did=f"{did}@serial:{safe_port}"
            frame={**frame,"device_id":did}
        if kind=="hello":
            old=self.current.pop(did,None)
            if old and old["session_id"]!=frame["session_id"]: self.store.finish_session(old["session_id"],"device_reset")
            self.diag.reset(did)
            self.hellos[did]=frame; self.source="simulated" if frame.get("simulated") or source=="simulated" else source
            self.store.start_session(frame,self.source); self.store.add_event(frame["session_id"],did,"hello",{"source":self.source,"platform":frame["platform"]})
            event={"event":"hello","received_at":now,"source":self.source,"frame":frame}
        else:
            hello=self.hellos.get(did)
            if hello and hello["session_id"]!=frame["session_id"]:
                raise ProtocolError("telemetry session_id does not match latest hello")
            if hello: validate_capability_values(frame,hello.get("capabilities",{}))
            previous=self.current.get(did)
            event_type="telemetry"
            if previous:
                old_seq=previous["sequence"]
                if frame["sequence"]>old_seq+1:
                    detail={"from_sequence":old_seq,"to_sequence":frame["sequence"],"missing":frame["sequence"]-old_seq-1}; self.store.add_event(frame["session_id"],did,"sequence_gap",detail)
                    await self.publish({"event":"sequence_gap","device_id":did,**detail})
                if frame["uptime_ms"]<previous["uptime_ms"]:
                    self.diag.reset(did); detail={"previous_uptime_ms":previous["uptime_ms"],"uptime_ms":frame["uptime_ms"]}; self.store.add_event(frame["session_id"],did,"reset",detail); await self.publish({"event":"reset","device_id":did,**detail})
            self.store.add_sample(frame,now)
            self.stale_devices.discard(did)
            normalized={**frame,"received_at":now,"source":"simulated" if frame.get("simulated") or source=="simulated" else source,"connection_state":"connected","platform":hello.get("platform",{}) if hello else {},"capabilities":flatten_capabilities(hello.get("capabilities",{})) if hello else {}}
            related=self.store.events(frame["session_id"],limit=100)
            fs=self.diag.evaluate(normalized,received_at=now,events=[{**e,"type":e["type"]} for e in related]); self.findings[did]=fs
            self.current[did]=normalized; event={"event":event_type,"received_at":now,"source":normalized["source"],"frame":normalized,"diagnostics":fs}
        await self.publish(event)
        return event
    def list_ports(self)->list[dict]:
        try:
            if list_ports: return [{"device":p.device,"description":p.description,"hwid":p.hwid} for p in list_ports.comports()]
            paths=[]
            for pattern in ("/dev/ttyUSB*","/dev/ttyACM*","/dev/ttyS*","/dev/serial/by-id/*"):
                paths.extend(Path("/").glob(pattern.lstrip("/")))
            return [{"device":str(p),"description":"Serial device","hwid":"platform fallback"} for p in sorted(set(paths))]
        except Exception as exc: log.exception("serial port enumeration failed"); return []
    def connect(self,port:str,baud:int)->None:
        if self.serial_thread and self.serial_thread.is_alive(): raise RuntimeError("a serial connection is already active")
        self.loop=asyncio.get_running_loop(); self.stop_event.clear(); self.port=port; self.source="serial"
        self.serial_thread=threading.Thread(target=self._serial_loop,args=(port,baud,self.loop),name="emsl-serial",daemon=True); self.serial_thread.start()
    def _serial_loop(self,port:str,baud:int,loop:asyncio.AbstractEventLoop)->None:
        framer=FrameBuffer(MAX_FRAME_BYTES); conn=None
        try:
            conn=serial.Serial(port,baudrate=baud,timeout=.25,write_timeout=.25)
            asyncio.run_coroutine_threadsafe(self.publish({"event":"transport_connected","port":port,"source":"serial"}),loop).result(3)
            while not self.stop_event.is_set():
                chunk=conn.read(128)
                if not chunk: continue
                for line in framer.feed(chunk):
                    try: asyncio.run_coroutine_threadsafe(self.ingest(line,"serial",port),loop).result(3)
                    except (ProtocolError,TimeoutError) as exc:
                        self.store.add_event(None,None,"frame_rejected",{"error":str(exc)}); asyncio.run_coroutine_threadsafe(self.publish({"event":"frame_rejected","error":str(exc)}),loop)
        except Exception as exc:
            log.exception("serial transport stopped"); self.store.add_event(None,None,"transport_error",{"port":port,"error":str(exc)})
            try: asyncio.run_coroutine_threadsafe(self.publish({"event":"transport_error","port":port,"error":str(exc)}),loop)
            except Exception: pass
        finally:
            if conn:
                try: conn.close()
                except Exception: pass
            self.port=None
            try:
                asyncio.run_coroutine_threadsafe(self._serial_disconnected(port),loop).result(3)
            except Exception: pass
    async def _serial_disconnected(self,port:str)->None:
        self.port=None
        self.source="offline"
        for did,current in list(self.current.items()):
            if current.get("source")=="serial":
                self.store.finish_session(current["session_id"])
                self.current[did]={**current,"connection_state":"disconnected"}
        await self.publish({"event":"transport_disconnected","port":port,"source":"serial"})
    async def disconnect(self)->None:
        self.stop_event.set()
        if self.serial_thread and self.serial_thread.is_alive(): await asyncio.to_thread(self.serial_thread.join,2)
        if self.sim_task:
            self.sim_task.cancel()
            try: await self.sim_task
            except asyncio.CancelledError: pass
            self.sim_task=None
        for did,current in list(self.current.items()):
            self.store.finish_session(current["session_id"]); self.current[did]={**current,"connection_state":"disconnected"}; await self.publish({"event":"transport_disconnected","device_id":did,"source":current.get("source")})
        self.source="offline"
    async def stop_sim(self)->None:
        if self.sim_task:
            self.sim_task.cancel()
            try: await self.sim_task
            except asyncio.CancelledError: pass
            self.sim_task=None
        if self.source=="simulated":
            for did,current in list(self.current.items()):
                if current.get("source")=="simulated":
                    self.store.finish_session(current["session_id"],"simulator_stopped");self.current[did]={**current,"connection_state":"disconnected"};await self.publish({"event":"transport_disconnected","device_id":did,"source":"simulated"})
            self.source="offline"
    async def stale_monitor(self)->None:
        while True:
            await asyncio.sleep(1)
            now=time.time()
            for did,frame in list(self.current.items()):
                age=now-frame.get("received_at",now)
                if age>self.diag.stale_after_seconds and did not in self.stale_devices:
                    self.stale_devices.add(did)
                    self.current[did]={**frame,"connection_state":"stale"}
                    self.store.add_event(frame.get("session_id"),did,"stale",{"age_seconds":age,"gateway_receive_time":frame.get("received_at")})
                    fs=self.diag.evaluate(frame,received_at=frame.get("received_at"),events=self.store.events(frame.get("session_id"),limit=100)); self.findings[did]=fs
                    await self.publish({"event":"stale","device_id":did,"age_seconds":age,"findings":fs,"source":frame.get("source")})
    async def start_sim(self,scenario:str,interval_ms:int)->None:
        if self.serial_thread and self.serial_thread.is_alive(): raise RuntimeError("disconnect serial before starting simulator")
        if self.sim_task: raise RuntimeError("simulator is already running")
        self.loop=asyncio.get_running_loop(); self.source="simulated"; self.sim_task=asyncio.create_task(self._simulate(scenario,interval_ms/1000))
    async def _simulate(self,scenario:str,interval:float)->None:
        did="sim-esp32"; sid="S-"+uuid.uuid4().hex[:10]; start=time.monotonic(); seq=0; heap=172000; minimum=heap
        hello={"protocol_version":"1.0","type":"hello","device_id":did,"session_id":sid,"sequence":0,"uptime_ms":0,"sampling_interval_ms":int(interval*1000),"platform":{"vendor":"Espressif","mcu":"ESP32","board":"ESP32 DevKit V1","architecture":"Xtensa","framework":"Arduino-ESP32","firmware_version":"sim-0.1.0"},"capabilities":{"memory":{"free_heap":"supported","heap_min":"supported","largest_block":"supported"},"cpu":{"frequency":"supported","cores":"supported","utilization":"unsupported"}},"simulated":True}
        try:
            await self.ingest(hello,"simulated")
            while True:
                seq+=1; elapsed=int((time.monotonic()-start)*1000)
                if scenario=="leak": heap-=int(interval*190)
                elif scenario=="noisy": heap+=(-1 if seq%2 else 1)*150
                elif scenario=="reconnect" and seq%15==0:
                    heap=172000; self.diag.reset(did); self.store.add_event(sid,did,"reset",{"uptime_ms":elapsed,"scenario":"simulated"}); await self.publish({"event":"reset","device_id":did,"simulated":True,"uptime_ms":elapsed})
                heap=max(6000,heap); minimum=min(minimum,heap)
                frame={"protocol_version":"1.0","type":"telemetry","device_id":did,"session_id":sid,"sequence":seq,"uptime_ms":elapsed,"timestamp_ms":int(time.time()*1000),"sampling_interval_ms":int(interval*1000),"metrics":{"memory":{"free_heap_bytes":heap,"minimum_free_heap_bytes":minimum,"largest_free_block_bytes":int(heap*.72),"sram_total_bytes":327680},"cpu":{"frequency_hz":240000000,"utilization_percent":None,"core_count":2}},"simulated":True}
                await self.ingest(frame,"simulated"); await asyncio.sleep(interval)
        except asyncio.CancelledError: raise
        finally: self.store.finish_session(sid,"simulator_stopped")

def create_app(gateway:Gateway|None=None)->Starlette:
    g=gateway or Gateway()
    @asynccontextmanager
    async def lifespan(app):
        g.stale_task=asyncio.create_task(g.stale_monitor())
        try: yield
        finally:
            if g.stale_task:
                g.stale_task.cancel()
                try: await g.stale_task
                except asyncio.CancelledError: pass
            await g.disconnect()
    async def index(request):
        path=ROOT/"apps"/"dashboard"/"index.html"
        return FileResponse(path) if path.exists() else JSONResponse({"name":"EMSL Gateway","status":"dashboard not installed"})
    async def health(request): return JSONResponse({"status":"ok","gateway_version":__version__,"protocol_version":"1.0","transport":g.source,"serial_port":g.port,"max_frame_bytes":MAX_FRAME_BYTES})
    async def ports(request): return JSONResponse({"ports":g.list_ports()})
    async def connect(request):
        try: body=await request.json()
        except Exception: raise HTTPException(400,"expected JSON body")
        port=body.get("port"); baud=body.get("baudrate",115200)
        if not isinstance(port,str) or not port or len(port)>256 or not isinstance(baud,int) or not 1200<=baud<=2000000: raise HTTPException(422,"port and valid baudrate are required")
        try: g.connect(port,baud); return JSONResponse({"status":"connecting","port":port,"baudrate":baud})
        except RuntimeError as exc: raise HTTPException(409,str(exc))
    async def disconnect(request): await g.disconnect(); return JSONResponse({"status":"disconnected"})
    async def sim_start(request):
        try: body=await request.json()
        except Exception: raise HTTPException(400,"expected JSON body")
        scenario=body.get("scenario","healthy"); interval=body.get("interval_ms",1000)
        if scenario not in {"healthy","leak","noisy","reconnect"} or not isinstance(interval,int) or not 250<=interval<=3600000: raise HTTPException(422,"invalid simulator scenario or interval")
        try: await g.start_sim(scenario,interval); return JSONResponse({"status":"running","scenario":scenario,"simulated":True})
        except RuntimeError as exc: raise HTTPException(409,str(exc))
    async def sim_stop(request): await g.stop_sim(); return JSONResponse({"status":"stopped"})
    async def devices(request):
        now=time.time()
        return JSONResponse({"devices":[{"device_id":did,"source":f.get("source"),"platform":f.get("platform"),"capabilities":f.get("capabilities"),"last_received_at":f.get("received_at"),"age_seconds":max(0,now-f.get("received_at",now)),"state":f.get("connection_state","stale"),"simulated":f.get("simulated",False)} for did,f in g.current.items()]})
    async def device_diagnostics(request):
        did=request.path_params["device_id"]; current=g.current.get(did)
        if current: g.findings[did]=g.diag.evaluate(current,received_at=current.get("received_at"),events=g.store.events(current.get("session_id"),limit=100))
        findings=g.findings.get(did,[])
        return JSONResponse({"device_id":did,"findings":findings,"recommendations":advise(findings)})
    async def sessions(request): return JSONResponse({"sessions":g.store.sessions()})
    async def session(request):
        found=g.store.session(request.path_params["session_id"])
        if not found: raise HTTPException(404,"session not found")
        return JSONResponse(found)
    async def samples(request):
        try: limit=int(request.query_params.get("limit","1000"))
        except ValueError: raise HTTPException(422,"limit must be an integer")
        return JSONResponse({"samples":g.store.samples(request.path_params["session_id"],limit)})
    async def export(request):
        sid=request.path_params["session_id"]; fmt=request.query_params.get("format","json")
        try: body=g.store.export_session(sid,fmt)
        except KeyError: raise HTTPException(404,"session not found")
        except ValueError as exc: raise HTTPException(400,str(exc))
        safe_id=re.sub(r"[^A-Za-z0-9_.-]","_",sid)
        return PlainTextResponse(body,media_type="application/json" if fmt=="json" else "text/csv",headers={"Content-Disposition":f'attachment; filename="emsl-{safe_id}.{fmt}"'})
    async def import_session(request):
        try:
            raw=await request.body()
            if len(raw)>8*1024*1024: raise HTTPException(413,"session import exceeds 8 MiB limit")
            body=json.loads(raw);sid=g.store.import_session(body.get("data",{}));return JSONResponse({"session_id":sid,"status":"imported"})
        except HTTPException: raise
        except (KeyError,ValueError) as exc: raise HTTPException(400,str(exc))
        except Exception: raise HTTPException(400,"expected a session export JSON object")
    async def websocket(ws):
        await ws.accept(); q:asyncio.Queue=asyncio.Queue(maxsize=200); g.queues.add(q)
        try:
            await ws.send_json({"event":"snapshot","devices":[{"frame":f,"diagnostics":g.findings.get(did,[])} for did,f in g.current.items()]})
            while True: await ws.send_json(await q.get())
        except WebSocketDisconnect: pass
        finally: g.queues.discard(q)
    routes=[Route("/",index),Route("/api/health",health),Route("/api/ports",ports),Route("/api/connect",connect,methods=["POST"]),Route("/api/disconnect",disconnect,methods=["POST"]),Route("/api/simulator/start",sim_start,methods=["POST"]),Route("/api/simulator/stop",sim_stop,methods=["POST"]),Route("/api/devices",devices),Route("/api/devices/{device_id}/diagnostics",device_diagnostics),Route("/api/sessions",sessions),Route("/api/sessions/{session_id}",session),Route("/api/sessions/{session_id}/samples",samples),Route("/api/sessions/{session_id}/export",export),Route("/api/sessions/import",import_session,methods=["POST"]),WebSocketRoute("/ws/telemetry",websocket)]
    assets=ROOT/"apps"/"dashboard"
    if assets.is_dir(): routes.append(Mount("/assets",app=StaticFiles(directory=assets),name="dashboard-assets"))
    service=Starlette(routes=routes,lifespan=lifespan,exception_handlers={HTTPException:lambda request,exc:JSONResponse({"detail":exc.detail},status_code=exc.status_code)})
    service.state.gateway=g
    return service

app=create_app()
def main()->None:
    parser=argparse.ArgumentParser(description="EMSL local monitoring gateway"); parser.add_argument("--host",default="127.0.0.1"); parser.add_argument("--port",type=int,default=8765); parser.add_argument("--db",default=os.getenv("EMSL_DB_PATH","~/.emsl/emsl.sqlite")); args=parser.parse_args()
    if args.host not in {"127.0.0.1","localhost","::1"}: parser.error("EMSL gateway binds to loopback by design")
    service=create_app(Gateway(Store(args.db))); uvicorn.run(service,host=args.host,port=args.port,log_level="info")
if __name__=="__main__": main()
