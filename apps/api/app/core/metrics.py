"""Lightweight process memory metrics without extra binary dependencies."""

from __future__ import annotations

import resource
import sys
from pathlib import Path

_PROC_STATUS = Path("/proc/self/status")


def get_process_memory_mb() -> float:
    """Return live process resident set size (RSS) in MiB."""
    if _PROC_STATUS.exists():
        try:
            for line in _PROC_STATUS.read_text(encoding="utf-8").splitlines():
                if line.startswith("VmRSS:"):
                    parts = line.split()
                    if len(parts) >= 2:
                        rss_kb = int(parts[1])
                        return round(rss_kb / 1024.0, 2)
        except OSError:
            pass

    max_rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    if sys.platform == "darwin":
        return round(max_rss / (1024.0 * 1024.0), 2)
    return round(max_rss / 1024.0, 2)
