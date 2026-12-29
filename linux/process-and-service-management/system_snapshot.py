#!/usr/bin/env python3
"""Print a small system snapshot by reading Linux /proc files.

Why /proc? Tools like `uptime`, `free` and `top` are not magic -- they read
the same pseudo-files this script reads:

- /proc/loadavg  -> load averages for the last 1, 5 and 15 minutes
- /proc/meminfo  -> memory figures in kibibytes (kB in the file means KiB)
- /proc/uptime   -> seconds since boot, and total idle seconds across CPUs

Reading them directly is a good way to understand what the familiar
commands are actually showing. The parsing functions take plain text so
they can be unit-tested without touching a real /proc.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Snapshot:
    load_1m: float
    load_5m: float
    load_15m: float
    mem_total_kib: int
    mem_available_kib: int
    uptime_seconds: float

    @property
    def mem_used_percent(self) -> float:
        """Percentage of RAM that is not available for new work.

        MemAvailable (not MemFree) is the right figure: Linux uses spare
        RAM for cache, and that cache can be reclaimed, so "free" alone
        makes a healthy system look like it is running out of memory.
        """
        if self.mem_total_kib == 0:
            return 0.0
        used = self.mem_total_kib - self.mem_available_kib
        return round(used / self.mem_total_kib * 100, 1)


def parse_loadavg(text: str) -> tuple[float, float, float]:
    """Parse /proc/loadavg, e.g. '0.42 0.35 0.28 2/431 12345'."""
    parts = text.split()
    if len(parts) < 3:
        raise ValueError(f"unexpected loadavg format: {text!r}")
    return float(parts[0]), float(parts[1]), float(parts[2])


def parse_meminfo(text: str) -> dict[str, int]:
    """Parse /proc/meminfo into {name: value_in_kib}.

    Lines look like 'MemTotal:       16384000 kB'. A few lines have no
    unit; those values are stored as-is.
    """
    values: dict[str, int] = {}
    for line in text.splitlines():
        if ":" not in line:
            continue
        name, rest = line.split(":", 1)
        fields = rest.split()
        if fields and fields[0].isdigit():
            values[name.strip()] = int(fields[0])
    return values


def parse_uptime(text: str) -> float:
    """Parse /proc/uptime, e.g. '123456.78 987654.32' -> 123456.78."""
    parts = text.split()
    if not parts:
        raise ValueError("empty uptime content")
    return float(parts[0])


def format_uptime(seconds: float) -> str:
    """Human-readable uptime, e.g. 90061 -> '1d 1h 1m'."""
    total_minutes = int(seconds) // 60
    days, remainder = divmod(total_minutes, 24 * 60)
    hours, minutes = divmod(remainder, 60)
    if days:
        return f"{days}d {hours}h {minutes}m"
    if hours:
        return f"{hours}h {minutes}m"
    return f"{minutes}m"


def read_snapshot(proc_root: Path = Path("/proc")) -> Snapshot:
    load_1m, load_5m, load_15m = parse_loadavg(
        (proc_root / "loadavg").read_text(encoding="utf-8")
    )
    meminfo = parse_meminfo((proc_root / "meminfo").read_text(encoding="utf-8"))
    uptime = parse_uptime((proc_root / "uptime").read_text(encoding="utf-8"))
    return Snapshot(
        load_1m=load_1m,
        load_5m=load_5m,
        load_15m=load_15m,
        mem_total_kib=meminfo.get("MemTotal", 0),
        # Older kernels may not report MemAvailable; fall back to MemFree.
        mem_available_kib=meminfo.get("MemAvailable", meminfo.get("MemFree", 0)),
        uptime_seconds=uptime,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--proc-root",
        type=Path,
        default=Path("/proc"),
        help="directory containing loadavg/meminfo/uptime (default: /proc)",
    )
    args = parser.parse_args()

    snap = read_snapshot(args.proc_root)
    print(f"Uptime        : {format_uptime(snap.uptime_seconds)}")
    print(f"Load average  : {snap.load_1m:.2f} (1m)  "
          f"{snap.load_5m:.2f} (5m)  {snap.load_15m:.2f} (15m)")
    print(f"Memory total  : {snap.mem_total_kib / 1024:.0f} MiB")
    print(f"Memory avail. : {snap.mem_available_kib / 1024:.0f} MiB "
          f"({snap.mem_used_percent}% in use)")


if __name__ == "__main__":
    main()
