# triz-crucible

[![CI](https://github.com/skupriienko/triz-crucible/actions/workflows/ci.yml/badge.svg)](https://github.com/skupriienko/triz-crucible/actions/workflows/ci.yml) ![Version v1.0.1](https://img.shields.io/badge/version-v1.0.1-blue.svg) ![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-3776AB.svg) ![Zero Dependencies](https://img.shields.io/badge/dependencies-0%20runtime-2ea44f.svg) ![MCP 2026-07-28](https://img.shields.io/badge/MCP-2026--07--28-6f42c1.svg) ![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-green.svg) [![Try Live](https://img.shields.io/badge/Try%20Live-skupriienko.github.io%2F%23ai--lab-ff69b4.svg)](https://skupriienko.github.io/#ai-lab)

Break engineering deadlocks where improving one metric degrades another: Altshuller 39x39 TRIZ contradiction resolver, Ideal Final Result (IFR) ideality scorer, 5-stage Metis protocol, MVE slicer, and Atlas traceability gate.

## Installation

```bash
pip install -e .
```

## Quickstart

Run the verified quickstart script:

```bash
python examples/quickstart.py
triz-crucible --help
```

```python
"""Quickstart example for triz-crucible."""

from triz_crucible import (
    SeparationAxis,
    compile_ifr,
    decode_contradiction,
    reduce_to_mve,
    verify_atlas_links,
)

res = decode_contradiction(9, 27, separation_axis=SeparationAxis.TIME)
assert res.principles

ifr = compile_ifr("cache", "zero stale reads", harm_count=1, cost_units=2.0, benefit_units=12.0)
assert ifr.ideality_score > 0

mve = reduce_to_mve([{"name": "core", "effort": 2.0, "value": 10.0}], effort_budget=3.0)
assert "core" in mve.selected_features

atlas = verify_atlas_links([1, 2], ["mod_a"], {"mod_a": [1, 2]})
assert atlas.traceable is True
print("triz-crucible quickstart OK:", res.principles[0].name)
```

## Technical Architecture & Specialist Reference

See [docs/spec.md](docs/spec.md) for the full specification.

| Component | Responsibility |
| :--- | :--- |
| `engine.py` | Core solvers (`decode_contradiction`, `compile_ifr`, `run_metis_protocol`, `reduce_to_mve`, `verify_atlas_links`). |
| `models.py` | Typed models (`SeparationAxis`, `InventivePrinciple`, `ContradictionResolution`, `IfrResult`, `MetisProtocolResult`, `MveSliceResult`, `AtlasLinkReport`). |
| `cli.py` & `mcp_server.py` | CLI (`decode`, `ifr`, `metis`, `mve`, `atlas`, `selftest`, `version`) and MCP server. |

- **CLI subcommands:** `decode`, `ifr`, `metis`, `mve`, `atlas`, `selftest`, `version`
- **MCP server:** `triz-crucible-mcp` (stdio JSON-RPC 2.0)

## When NOT to Use

- You need CAD/FEA physics simulation or patent-database semantic search.
- Your trade-off is purely a continuous linear program (use SciPy/OR-Tools).
- You want generative LLM brainstorming without structured Altshuller matrix lookup.

## Maintainer

Serhii Kupriienko (@skupriienko) — https://github.com/skupriienko · https://skupriienko.github.io/
