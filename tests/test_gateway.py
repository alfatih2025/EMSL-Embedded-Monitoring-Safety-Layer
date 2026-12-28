import asyncio,json,tempfile,time,unittest
from pathlib import Path
from starlette.testclient import TestClient
from emsl.diagnostics import Diagnostics
from emsl.gateway import Gateway,create_app
from emsl.protocol import ProtocolError
from emsl.simulator import frames
from emsl.storage import Store

class GatewayTests(unittest.IsolatedAsyncioTestCase):
    async def test_unconfigured_serial_devices_are_isolated_by_port(self):
        with tempfile.TemporaryDirectory() as td:
            g=Gateway(Store(Path(td)/"ports.db"))
            hello=json.loads((Path(__file__).parent/"fixtures"/"rp2040-hello.json").read_text())
            hello={**hello,"device_id":"pico-unconfigured","session_id":"pico-session"}
            await g.ingest(hello,"serial","/dev/ttyACM0")
            telemetry={"protocol_version":"1.0","type":"telemetry","device_id":hello["device_id"],"session_id":hello["session_id"],"sequence":1,"uptime_ms":1000,"timestamp_ms":1000,"sampling_interval_ms":2000,"metrics":{"memory":{"sram_total_bytes":270336},"cpu":{"frequency_hz":133000000,"core_count":2,"utilization_percent":None}},"simulated":False}
            await g.ingest(telemetry,"serial","/dev/ttyACM0")
            hello_two={**hello,"device_id":"uno-unconfigured","session_id":"uno-session"}
            await g.ingest(hello_two,"serial","/dev/ttyUSB0")
            self.assertIn("pico-unconfigured@serial:dev_ttyACM0",g.hellos)
            self.assertIn("uno-unconfigured@serial:dev_ttyUSB0",g.hellos)
            await g._serial_disconnected("/dev/ttyACM0")
            self.assertEqual(g.source,"offline")
            self.assertEqual(g.port,None)
            g.store.close()

    async def test_sequence_gaps_reset_and_capability_contract(self):
        with tempfile.TemporaryDirectory() as td:
            g=Gateway(Store(Path(td)/"g.db")); flow=list(frames(count=0)); hello=flow[0]
            await g.ingest(hello,"simulated")
            first=list(frames(count=1))[1]; first["session_id"]=hello["session_id"]; first["sequence"]=1; first["uptime_ms"]=1000
            await g.ingest(first,"simulated")
            gap={**first,"sequence":4,"uptime_ms":4000}; await g.ingest(gap,"simulated")
            reset={**first,"sequence":5,"uptime_ms":2}; await g.ingest(reset,"simulated")
            kinds={x["type"] for x in g.store.events(hello["session_id"])}
            self.assertIn("sequence_gap",kinds);self.assertIn("reset",kinds)
            bad={**first,"metrics":{"memory":{"free_heap_bytes":0},"cpu":{"frequency_hz":240000000,"core_count":2,"utilization_percent":10}}}
            with self.assertRaises(ProtocolError): await g.ingest(bad,"simulated")
            g.store.close()

    def test_http_simulator_websocket_and_dashboard_assets(self):
        with tempfile.TemporaryDirectory() as td:
            g=Gateway(Store(Path(td)/"g.db")); app=create_app(g)
            with TestClient(app) as client:
                self.assertEqual(client.get("/api/health").status_code,200)
                self.assertIn("field instruments",client.get("/").text.lower())
                self.assertEqual(client.get("/assets/styles.css").status_code,200)
                with client.websocket_connect("/ws/telemetry") as ws:
                    snapshot=ws.receive_json();self.assertEqual(snapshot["event"],"snapshot")
                    r=client.post("/api/simulator/start",json={"scenario":"leak","interval_ms":250});self.assertEqual(r.status_code,200)
                    first=ws.receive_json();self.assertEqual(first["event"],"hello")
                    telemetry=ws.receive_json();self.assertTrue(telemetry["frame"]["simulated"])
                    self.assertEqual(client.get("/api/sessions").status_code,200)
                    sid=telemetry["frame"]["session_id"]
                    exported=client.get(f"/api/sessions/{sid}/export?format=json");self.assertEqual(exported.status_code,200)
                    self.assertEqual(client.post("/api/simulator/stop").status_code,200)
                    self.assertEqual(client.get("/api/devices").json()["devices"][0]["state"],"disconnected")

    async def test_stale_monitor_marks_current_and_persists_event(self):
        with tempfile.TemporaryDirectory() as td:
            g=Gateway(Store(Path(td)/"stale.db"));g.diag=Diagnostics(stale_after_seconds=.01)
            hello,sample=list(frames(count=1));await g.ingest(hello,"simulated");await g.ingest(sample,"simulated")
            monitor=asyncio.create_task(g.stale_monitor());await asyncio.sleep(1.05);monitor.cancel()
            try:await monitor
            except asyncio.CancelledError:pass
            self.assertEqual(g.current[hello["device_id"]]["connection_state"],"stale")
            self.assertIn("stale",{e["type"] for e in g.store.events(hello["session_id"])})
            g.store.close()

if __name__=="__main__":unittest.main()
