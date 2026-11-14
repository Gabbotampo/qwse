from __future__ import annotations

import os
import sys
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from qwse_p4.memsample import MemSampler, meminfo, sample  # noqa: E402


class TestMemSampler(unittest.TestCase):
    def test_phases_and_peaks(self):
        with MemSampler(pid=os.getpid(), interval=0.02) as m:
            m.phase("idle")
            time.sleep(0.1)
            m.phase("alloc")
            big = bytearray(64 * 2 ** 20)          # 64 MiB in this process
            for i in range(0, len(big), 4096):
                big[i] = 1
            time.sleep(0.1)
            m.phase("free")
            del big
            time.sleep(0.05)
        s = m.summary()
        self.assertIn("alloc", s)
        self.assertGreater(s["alloc"]["rss_gib"]["peak"], s["idle"]["rss_gib"]["peak"] + 0.04)
        self.assertGreaterEqual(s["alloc"]["samples"], 2)
        self.assertIn("_swap_growth_gib", s)

    def test_sample_fields(self):
        x = sample()
        self.assertGreater(x["ram_used"], 0)
        self.assertIn("MemAvailable", meminfo())
        with self.assertRaises(ValueError):
            MemSampler(interval=0)


if __name__ == "__main__":
    unittest.main()
