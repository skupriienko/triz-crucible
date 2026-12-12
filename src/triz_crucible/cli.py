"""CLI entrypoint for triz-crucible."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from .engine import compile_ifr, decode_contradiction, reduce_to_mve, run_metis_protocol, verify_atlas_links
from .models import SeparationAxis

VERSION = "1.0.2"


def _run_selftest() -> dict[str, Any]:
    dec = decode_contradiction(9, 27)
    ifr = compile_ifr("CI gate", "zero-latency verification")
    met = run_metis_protocol("Slow test suite")
    mve = reduce_to_mve(
        [{"name": "core", "value": 10, "effort": 2}, {"name": "ui", "value": 2, "effort": 5}],
        effort_budget=4,
    )
    atl = verify_atlas_links([11, 35], ["engine.py"], {"engine.py": [11, 35]})
    all_ok = (
        len(dec.principles) == 4
        and ifr.ideality_score > 0
        and len(met.stages) == 5
        and mve.selected_features == ["core"]
        and atl.traceable
    )
    return {
        "ok": all_ok,
        "checks": {
            "triz_39x39": len(dec.principles) == 4,
            "ifr_compiler": ifr.ideality_score > 0,
            "metis_protocol": len(met.stages) == 5,
            "embodiment_mve": mve.selected_features == ["core"],
            "atlas_linker": atl.traceable,
        },
        "version": VERSION,
    }


def main(argv: list[str] | None = None) -> int:
    """Run the TRIZ Contradiction & Metis Crucible CLI."""
    parser = argparse.ArgumentParser(
        prog="triz-crucible",
        description="TRIZ 39x39 Contradiction Decoder, IFR, Metis Protocol, MVE & Atlas Linker",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_dec = sub.add_parser("decode", help="Decode a 39x39 Technical Contradiction")
    p_dec.add_argument("--improving", required=True, type=int)
    p_dec.add_argument("--worsening", required=True, type=int)
    p_dec.add_argument("--axis", type=str, default="TIME")
    p_dec.add_argument("--json", action="store_true")

    p_ifr = sub.add_parser("ifr", help="Compile an Ideal Final Result (IFR)")
    p_ifr.add_argument("--system", required=True, type=str)
    p_ifr.add_argument("--benefit", required=True, type=str)
    p_ifr.add_argument("--json", action="store_true")

    p_met = sub.add_parser("metis", help="Run the 5-stage Metis BWI protocol")
    p_met.add_argument("--problem", required=True, type=str)
    p_met.add_argument("--json", action="store_true")

    p_mve = sub.add_parser("mve", help="Reduce features JSON to vertical-slice MVE")
    p_mve.add_argument("json_path", type=Path)
    p_mve.add_argument("--budget", required=True, type=float)
    p_mve.add_argument("--json", action="store_true")

    p_atl = sub.add_parser("atlas", help="Verify principle-to-module traceability JSON")
    p_atl.add_argument("json_path", type=Path)
    p_atl.add_argument("--json", action="store_true")

    p_st = sub.add_parser("selftest", help="Run built-in deterministic self-test")
    p_st.add_argument("--json", action="store_true")

    p_ver = sub.add_parser("version", help="Show version")
    p_ver.add_argument("--json", action="store_true")

    args = parser.parse_args(argv)

    if args.command == "decode":
        res = decode_contradiction(args.improving, args.worsening, separation_axis=SeparationAxis(args.axis))
        print(json.dumps(res.to_dict(), indent=2))
        return 0
    if args.command == "ifr":
        print(json.dumps(compile_ifr(args.system, args.benefit).to_dict(), indent=2))
        return 0
    if args.command == "metis":
        print(json.dumps(run_metis_protocol(args.problem).to_dict(), indent=2))
        return 0
    if args.command == "mve":
        feats = json.loads(args.json_path.read_text(encoding="utf-8"))
        print(json.dumps(reduce_to_mve(feats, args.budget).to_dict(), indent=2))
        return 0
    if args.command == "atlas":
        data = json.loads(args.json_path.read_text(encoding="utf-8"))
        rep = verify_atlas_links(data["principle_ids"], data["modules"], data["links"])
        print(rep.to_json(indent=2))
        return 0 if rep.traceable else 1
    if args.command == "selftest":
        st = _run_selftest()
        print(json.dumps(st, indent=2))
        return 0 if st["ok"] else 1
    if args.command == "version":
        payload = {"name": "triz-crucible", "version": VERSION, "license": "Apache-2.0"}
        print(json.dumps(payload, indent=2))
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
