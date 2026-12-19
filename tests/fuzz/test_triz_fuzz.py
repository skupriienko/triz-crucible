"""Fuzz tests for TRIZ decoder, MVE reducer, and MCP 4 MiB stdio guard."""

from __future__ import annotations

import random

from triz_crucible import decode_contradiction, reduce_to_mve
from triz_crucible.mcp_server import MAX_MESSAGE_BYTES, handle_raw_line
from triz_crucible.models import SeparationAxis


def test_fuzz_triz_and_mve_never_crash() -> None:
    rng = random.Random(56)  # noqa: S311
    axes = list(SeparationAxis)
    for _ in range(50):
        imp = rng.randint(1, 39)
        wors = rng.randint(1, 39)
        if imp == wors:
            wors = (imp % 39) + 1
        res = decode_contradiction(imp, wors, separation_axis=rng.choice(axes))
        assert len(res.principles) >= 1

        feats = [
            {"name": f"feat_{i}", "value": rng.uniform(1.0, 20.0), "effort": rng.uniform(0.5, 5.0)} for i in range(6)
        ]
        mve = reduce_to_mve(feats, effort_budget=rng.uniform(1.0, 12.0))
        assert mve.total_effort <= mve.budget + 1e-6


def test_fuzz_mcp_4mib_guard_and_bad_json() -> None:
    oversized = b'{"jsonrpc":"2.0","id":1,"method":"ping","params":{"pad":"' + (b"x" * MAX_MESSAGE_BYTES) + b'"}}\n'
    resp = handle_raw_line(oversized)
    assert resp is not None
    assert b"-32600" in resp

    for bad in (b"{broken\n", b"\xff\xfe\n", b"[1,2]\n", b'{"jsonrpc":"1.0"}\n'):
        out = handle_raw_line(bad)
        assert out is not None
        assert b'"error"' in out
