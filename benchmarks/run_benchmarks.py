"""Benchmark for ResearchOS discovery, equation extraction, and citation verification speed."""

from __future__ import annotations

import asyncio
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from research_os.engine import ResearchWorkspace


async def main() -> None:
    ws = ResearchWorkspace()
    t0 = time.perf_counter()
    for _ in range(50):
        await ws.discover("Hamiltonian conservation quantum neural", physics_mode=True)
    disc_ms = round((time.perf_counter() - t0) * 1000.0 / 50.0, 3)

    t1 = time.perf_counter()
    for _ in range(50):
        ws.verify_citations("See arXiv:1711.10561 and [Greydanus, 2019] and arXiv:9999.00001.")
    ver_ms = round((time.perf_counter() - t1) * 1000.0 / 50.0, 3)

    print(json.dumps({"papers": len(ws.papers), "avg_discover_ms": disc_ms, "avg_verify_ms": ver_ms}, indent=2))


if __name__ == "__main__":
    asyncio.run(main())
