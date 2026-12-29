"""Unit tests for system_snapshot.py -- run with: python3 -m unittest -v"""

import tempfile
import unittest
from pathlib import Path

from system_snapshot import (
    Snapshot,
    format_uptime,
    parse_loadavg,
    parse_meminfo,
    parse_uptime,
    read_snapshot,
)

SAMPLE_MEMINFO = """\
MemTotal:       16384000 kB
MemFree:         1024000 kB
MemAvailable:    8192000 kB
Buffers:          512000 kB
Cached:          4096000 kB
HugePages_Total:       0
"""


class TestParsers(unittest.TestCase):
    def test_parse_loadavg(self):
        self.assertEqual(parse_loadavg("0.42 0.35 0.28 2/431 12345\n"),
                         (0.42, 0.35, 0.28))

    def test_parse_loadavg_rejects_garbage(self):
        with self.assertRaises(ValueError):
            parse_loadavg("not-a-loadavg")

    def test_parse_meminfo(self):
        values = parse_meminfo(SAMPLE_MEMINFO)
        self.assertEqual(values["MemTotal"], 16384000)
        self.assertEqual(values["MemAvailable"], 8192000)
        self.assertEqual(values["HugePages_Total"], 0)

    def test_parse_uptime(self):
        self.assertAlmostEqual(parse_uptime("123456.78 987654.32\n"), 123456.78)


class TestFormatting(unittest.TestCase):
    def test_format_uptime(self):
        self.assertEqual(format_uptime(45), "0m")
        self.assertEqual(format_uptime(3600 + 120), "1h 2m")
        self.assertEqual(format_uptime(90061), "1d 1h 1m")

    def test_mem_used_percent_uses_available_not_free(self):
        snap = Snapshot(load_1m=0, load_5m=0, load_15m=0,
                        mem_total_kib=16384000, mem_available_kib=8192000,
                        uptime_seconds=0)
        self.assertEqual(snap.mem_used_percent, 50.0)


class TestReadSnapshot(unittest.TestCase):
    def test_reads_from_a_fake_proc_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "loadavg").write_text("1.00 0.50 0.25 1/100 999\n")
            (root / "meminfo").write_text(SAMPLE_MEMINFO)
            (root / "uptime").write_text("90061.5 80000.0\n")

            snap = read_snapshot(root)

            self.assertEqual(snap.load_1m, 1.00)
            self.assertEqual(snap.mem_total_kib, 16384000)
            self.assertEqual(format_uptime(snap.uptime_seconds), "1d 1h 1m")


if __name__ == "__main__":
    unittest.main()
