import json,tempfile,unittest
from pathlib import Path
from emsl.storage import Store
from emsl.simulator import frames

class StorageTests(unittest.TestCase):
    def test_samples_export_and_import_round_trip(self):
        with tempfile.TemporaryDirectory() as td:
            s=Store(Path(td)/"a.db"); fs=list(frames(count=2)); s.start_session(fs[0],"simulated")
            for f in fs[1:]: s.add_sample(f,1.0)
            data=json.loads(s.export_session(fs[0]["session_id"])); self.assertEqual(len(data["samples"]),2)
            data["session"]["session_id"]="imported-session"
            for f in data["samples"]: f["session_id"]="imported-session"
            t=Store(Path(td)/"b.db"); t.import_session(data); self.assertEqual(len(t.samples("imported-session")),2)
            self.assertIn("memory.free_heap_bytes",t.export_session("imported-session","csv"))
            s.close();t.close()
    def test_rejects_mismatched_or_invalid_export(self):
        with tempfile.TemporaryDirectory() as td:
            s=Store(Path(td)/"x.db")
            with self.assertRaises(ValueError):s.import_session({"format":"emsl-session","format_version":"9","session":{},"samples":[]})
            s.close()

if __name__=="__main__":unittest.main()
