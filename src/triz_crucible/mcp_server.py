"""MCP 2026-07-28 stdio JSON-RPC 2.0 server for triz-crucible."""

from __future__ import annotations

import json
import sys
from typing import Any, BinaryIO

from .engine import compile_ifr, decode_contradiction, reduce_to_mve, run_metis_protocol, verify_atlas_links
from .models import SeparationAxis

MCP_PROTOCOL_VERSION = "2026-07-28"
MAX_MESSAGE_BYTES = 4 * 1024 * 1024  # 4 MiB stdio frame guard
SERVER_NAME = "triz-crucible"
SERVER_VERSION = "1.0.2"

_TOOLS: list[dict[str, Any]] = [
    {
        "name": "triz_decode_contradiction",
        "description": "Resolve a 39x39 Altshuller Technical Contradiction and Physical Separation axis.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "improving_param": {"type": "integer"},
                "worsening_param": {"type": "integer"},
                "separation_axis": {"type": "string", "enum": ["TIME", "SPACE", "SCALE", "CONDITION"]},
            },
            "required": ["improving_param", "worsening_param"],
        },
    },
    {
        "name": "triz_compile_ifr",
        "description": "Compile an Ideal Final Result (IFR) statement and Ideality score.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "system": {"type": "string"},
                "desired_benefit": {"type": "string"},
                "cost_units": {"type": "number", "default": 1.0},
                "benefit_units": {"type": "number", "default": 10.0},
            },
            "required": ["system", "desired_benefit"],
        },
    },
    {
        "name": "metis_drive_protocol",
        "description": "Execute the 5-stage Metis BWI invention protocol.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "problem": {"type": "string"},
                "improving_param": {"type": "integer", "default": 9},
                "worsening_param": {"type": "integer", "default": 27},
            },
            "required": ["problem"],
        },
    },
    {
        "name": "embodiment_reduce_mve",
        "description": "Select the highest-value vertical-slice MVE within an effort budget.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "features": {"type": "array", "items": {"type": "object"}},
                "effort_budget": {"type": "number"},
            },
            "required": ["features", "effort_budget"],
        },
    },
    {
        "name": "atlas_link_principles",
        "description": "Verify TRIZ principle-to-module traceability.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "principle_ids": {"type": "array", "items": {"type": "integer"}},
                "modules": {"type": "array", "items": {"type": "string"}},
                "links": {"type": "object"},
            },
            "required": ["principle_ids", "modules", "links"],
        },
    },
]


def _jsonrpc_result(req_id: Any, result: Any) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": req_id, "result": result}


def _jsonrpc_error(req_id: Any, code: int, message: str) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": code, "message": message}}


def _tool_text_result(payload: Any, *, is_error: bool = False) -> dict[str, Any]:
    return {
        "content": [{"type": "text", "text": json.dumps(payload, indent=2)}],
        "isError": is_error,
    }


def _dispatch_tool(name: str, arguments: dict[str, Any]) -> dict[str, Any]:
    if name == "triz_decode_contradiction":
        try:
            axis = SeparationAxis(str(arguments.get("separation_axis", "TIME")))
            res = decode_contradiction(
                int(arguments["improving_param"]),
                int(arguments["worsening_param"]),
                separation_axis=axis,
            )
        except (KeyError, TypeError, ValueError) as exc:
            return _tool_text_result({"error": str(exc)}, is_error=True)
        return _tool_text_result(res.to_dict())

    if name == "triz_compile_ifr":
        try:
            ifr = compile_ifr(
                str(arguments["system"]),
                str(arguments["desired_benefit"]),
                cost_units=float(arguments.get("cost_units", 1.0)),
                benefit_units=float(arguments.get("benefit_units", 10.0)),
            )
        except (KeyError, TypeError, ValueError) as exc:
            return _tool_text_result({"error": str(exc)}, is_error=True)
        return _tool_text_result(ifr.to_dict())

    if name == "metis_drive_protocol":
        try:
            met = run_metis_protocol(
                str(arguments["problem"]),
                improving_param=int(arguments.get("improving_param", 9)),
                worsening_param=int(arguments.get("worsening_param", 27)),
            )
        except (KeyError, TypeError, ValueError) as exc:
            return _tool_text_result({"error": str(exc)}, is_error=True)
        return _tool_text_result(met.to_dict())

    if name == "embodiment_reduce_mve":
        try:
            mve = reduce_to_mve(list(arguments["features"]), float(arguments["effort_budget"]))
        except (KeyError, TypeError, ValueError) as exc:
            return _tool_text_result({"error": str(exc)}, is_error=True)
        return _tool_text_result(mve.to_dict())

    if name == "atlas_link_principles":
        try:
            pids = [int(x) for x in arguments["principle_ids"]]
            mods = [str(m) for m in arguments["modules"]]
            raw_links = arguments["links"]
            links = {str(k): [int(p) for p in v] for k, v in raw_links.items()}
            rep = verify_atlas_links(pids, mods, links)
        except (KeyError, TypeError, ValueError) as exc:
            return _tool_text_result({"error": str(exc)}, is_error=True)
        return _tool_text_result(rep.to_dict(), is_error=not rep.traceable)

    return _tool_text_result({"error": f"Unknown tool: {name}"}, is_error=True)


def handle_jsonrpc(request: dict[str, Any]) -> dict[str, Any] | None:
    """Process a single MCP JSON-RPC 2.0 request dict and return response dict (or None for notifications)."""
    req_id = request.get("id")
    method = request.get("method")
    if request.get("jsonrpc") != "2.0" or not isinstance(method, str):
        return _jsonrpc_error(req_id, -32600, "Invalid Request: expected jsonrpc='2.0' and string method.")

    params = request.get("params")
    if params is None:
        params_dict: dict[str, Any] = {}
    elif isinstance(params, dict):
        params_dict = params
    else:
        return _jsonrpc_error(req_id, -32602, "Invalid params: expected JSON object.")

    if method == "notifications/initialized" or method.startswith("notifications/"):
        return None

    if method == "initialize":
        return _jsonrpc_result(
            req_id,
            {
                "protocolVersion": MCP_PROTOCOL_VERSION,
                "capabilities": {"tools": {}},
                "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
            },
        )

    if method == "ping":
        return _jsonrpc_result(req_id, {})

    if method == "tools/list":
        return _jsonrpc_result(req_id, {"tools": _TOOLS})

    if method == "tools/call":
        tool_name = params_dict.get("name")
        arguments = params_dict.get("arguments", {})
        if not isinstance(tool_name, str) or not isinstance(arguments, dict):
            return _jsonrpc_error(req_id, -32602, "Invalid tools/call params: expected 'name' and 'arguments' object.")
        if tool_name not in {t["name"] for t in _TOOLS}:
            return _jsonrpc_error(req_id, -32601, f"Tool not found: {tool_name}")
        return _jsonrpc_result(req_id, _dispatch_tool(tool_name, arguments))

    return _jsonrpc_error(req_id, -32601, f"Method not found: {method}")


def handle_raw_line(raw_line: bytes) -> bytes | None:
    """Process a single raw UTF-8 JSON-RPC line with strict 4 MiB guard."""
    if len(raw_line) > MAX_MESSAGE_BYTES:
        err = _jsonrpc_error(None, -32600, f"Message exceeds maximum allowed size of {MAX_MESSAGE_BYTES} bytes.")
        return (json.dumps(err) + "\n").encode("utf-8")

    stripped = raw_line.strip()
    if not stripped:
        return None

    try:
        parsed = json.loads(stripped.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        err = _jsonrpc_error(None, -32700, f"Parse error: {exc}")
        return (json.dumps(err) + "\n").encode("utf-8")

    if not isinstance(parsed, dict):
        err = _jsonrpc_error(None, -32600, "Invalid Request: expected JSON object.")
        return (json.dumps(err) + "\n").encode("utf-8")

    resp = handle_jsonrpc(parsed)
    if resp is None:
        return None
    return (json.dumps(resp) + "\n").encode("utf-8")


def serve_stdio(stdin: BinaryIO | None = None, stdout: BinaryIO | None = None) -> int:
    """Run the MCP stdio JSON-RPC 2.0 loop until EOF."""
    in_stream = stdin or sys.stdin.buffer
    out_stream = stdout or sys.stdout.buffer

    while True:
        raw_line = in_stream.readline(MAX_MESSAGE_BYTES + 1)
        if not raw_line:
            break
        if len(raw_line) > MAX_MESSAGE_BYTES and not raw_line.endswith(b"\n"):
            while True:
                chunk = in_stream.read(65536)
                if not chunk or b"\n" in chunk:
                    break
        response_bytes = handle_raw_line(raw_line)
        if response_bytes is not None:
            out_stream.write(response_bytes)
            out_stream.flush()
    return 0


def main(argv: list[str] | None = None) -> int:
    """Entrypoint for triz-crucible-mcp."""
    _ = argv
    return serve_stdio()


if __name__ == "__main__":
    sys.exit(main())
