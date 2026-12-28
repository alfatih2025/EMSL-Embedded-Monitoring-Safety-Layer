import unittest
from scripts.stress_gateway import run

class StressTests(unittest.TestCase):
    def test_short_repeat_sampling_reconnect_stress(self):
        result=run(20)
        self.assertEqual(result["samples_written"],20)
        self.assertEqual(result["sessions"],4)
        self.assertEqual(result["malformed_or_oversized_rejections"],8)

if __name__=="__main__":unittest.main()
