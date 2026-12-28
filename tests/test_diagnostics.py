import unittest
from emsl.diagnostics import Diagnostics
from emsl.advisor import advise

def frame(seq,heap,*,caps=None,uptime=None):
    return {"type":"telemetry","device_id":"test-device","session_id":"s1","sequence":seq,"uptime_ms":seq*1000 if uptime is None else uptime,"metrics":{"memory":{"free_heap_bytes":heap,"largest_free_block_bytes":heap//4},"cpu":{"frequency_hz":16000000,"utilization_percent":None}},"capabilities":caps or {"memory.free_heap_bytes":"supported","memory.largest_free_block_bytes":"supported","cpu.utilization_percent":"unsupported"}}
class DiagnosticTests(unittest.TestCase):
    def test_low_heap_and_advisor_have_evidence(self):
        d=Diagnostics(low_heap_bytes=1000); found=d.evaluate(frame(1,500),received_at=0)
        item=next(x for x in found if x["id"]=="memory.low_free_heap"); self.assertEqual(item["severity"],"warning"); self.assertTrue(advise([item])[0]["verify_before_changing"]); self.assertTrue(item["evidence"])
    def test_trend_is_cautious_and_needs_minimum_samples(self):
        d=Diagnostics(low_heap_bytes=10,trend_window=5,min_trend_samples=4,min_decline_bytes=200,warmup_ms=0)
        for i,v in enumerate((2000,1900,1800)): self.assertNotIn("memory.possible_leak_pattern",{x["id"] for x in d.evaluate(frame(i,v))})
        found=d.evaluate(frame(3,1700)); item=next(x for x in found if x["id"]=="memory.possible_leak_pattern")
        self.assertIn("Possible leak",item["title"]); self.assertIn("not proof",item["caveat"].lower())
    def test_unsupported_metrics_do_not_alert(self):
        caps={"memory.free_heap_bytes":"unsupported","memory.largest_free_block_bytes":"unsupported"}
        f=frame(1,0,caps=caps); self.assertFalse(any(x["id"].startswith("memory.low") for x in Diagnostics().evaluate(f)))
    def test_fragmentation_heuristic_requires_supported_pair(self):
        d=Diagnostics(largest_block_ratio=.4); f=frame(1,1000); self.assertIn("memory.largest_block_degradation",{x["id"] for x in d.evaluate(f)})
        f["capabilities"]["memory.largest_free_block_bytes"]="unsupported"; f["metrics"]["memory"]["largest_free_block_bytes"]=None; self.assertNotIn("memory.largest_block_degradation",{x["id"] for x in d.evaluate(f)})
    def test_uptime_reset_clears_trend(self):
        d=Diagnostics(low_heap_bytes=10,trend_window=4,min_trend_samples=3,min_decline_bytes=100,warmup_ms=0)
        d.evaluate(frame(1,1000));d.evaluate(frame(2,900));d.reset("test-device")
        self.assertNotIn("memory.possible_leak_pattern",{x["id"] for x in d.evaluate(frame(0,800,uptime=0))})

    def test_warmup_suppresses_trend_but_low_heap_has_current_evidence(self):
        d=Diagnostics(low_heap_bytes=1000,min_trend_samples=3,warmup_ms=30000)
        found=d.evaluate(frame(1,500,uptime=1000))
        item=next(x for x in found if x["id"]=="memory.low_free_heap")
        self.assertEqual(item["evidence"][0]["value"],500)
        self.assertNotIn("memory.possible_leak_pattern",{x["id"] for x in found})

    def test_trend_requires_sustained_downward_fraction(self):
        d=Diagnostics(low_heap_bytes=10,trend_window=5,min_trend_samples=5,min_decline_bytes=200,min_declining_fraction=.75,warmup_ms=0)
        ids=set()
        for i,v in enumerate((2000,1800,2200,1600,1700)):
            ids={x["id"] for x in d.evaluate(frame(i,v))}
        self.assertNotIn("memory.possible_leak_pattern",ids)

if __name__=="__main__": unittest.main()
