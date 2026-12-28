import json
import unittest
from pathlib import Path
from emsl import MAX_FRAME_BYTES
from emsl.protocol import FrameBuffer, ProtocolError, encode_frame, validate_capability_values, validate_frame

FIX=Path(__file__).parent/"fixtures"
class ProtocolTests(unittest.TestCase):
    def read(self,name): return json.loads((FIX/name).read_text())
    def test_all_board_fixtures_validate_and_fit(self):
        for name in ("esp32-hello.json","esp32-telemetry.json","avr-hello.json","avr-telemetry.json","rp2040-hello.json"):
            with self.subTest(name=name): self.assertLessEqual(len(encode_frame(self.read(name))),MAX_FRAME_BYTES)
    def test_rejects_bad_version_and_invalid_capability_value(self):
        with self.assertRaises(ProtocolError): validate_frame(self.read("invalid-version.json"))
        hello=self.read("avr-hello.json"); sample=self.read("invalid-unsupported-zero.json")
        with self.assertRaises(ProtocolError): validate_capability_values(sample,hello["capabilities"])
    def test_unsupported_null_is_preserved_and_zero_can_be_real_when_supported(self):
        hello=self.read("avr-hello.json"); sample=self.read("avr-telemetry.json")
        validate_capability_values(sample,hello["capabilities"])
        sample["metrics"]["memory"]["free_sram_estimate_bytes"]=0
        validate_capability_values(sample,hello["capabilities"])
    def test_frame_buffer_bounds_and_recovers_after_oversized_line(self):
        b=FrameBuffer(16); self.assertEqual(b.feed(b"1234567890123456discarded\n{\"ok\":1}\n"),[b'{"ok":1}']); self.assertEqual(b.dropped,1)
    def test_rejects_oversized_and_malformed(self):
        with self.assertRaises(ProtocolError): validate_frame(b"x"*MAX_FRAME_BYTES)
        with self.assertRaises(ProtocolError): validate_frame(b"{no}\n")

if __name__=="__main__": unittest.main()
