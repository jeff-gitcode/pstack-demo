"""Minimal local stdio MCP server exposing the pstack workflow tools."""

from __future__ import annotations

import json
import sys
from typing import Any

from .app import run_target

PROTOCOL_VERSION = "2024-11-05"
SERVER_INFO = {"name": "pstack-poc", "version": "0.2.0"}
TOOLS: list[dict[str, Any]] = [
    {
        "name": "catalog",
        "description": "Validate the local pstack catalog and return exact counts and provenance.",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
    {
        "name": "plan_task",
        "description": "Route a task goal and done criteria to a pstack playbook and evidence contract.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "goal": {"type": "string"},
                "done_criteria": {"type": "array", "items": {"type": "string"}},
                "constraints": {"type": "array", "items": {"type": "string"}},
                "playbook": {"type": "string"},
            },
            "required": ["goal", "done_criteria"],
            "additionalProperties": False,
        },
    },
    {
        "name": "verify_completion",
        "description": "Verify completion evidence and human approval with the deterministic completion gate.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "goal": {"type": "string"},
                "done_criteria": {"type": "array", "items": {"type": "string"}},
                "constraints": {"type": "array", "items": {"type": "string"}},
                "playbook": {"type": "string"},
                "completion": {"type": "object"},
            },
            "required": ["goal", "done_criteria", "completion"],
            "additionalProperties": False,
        },
    },
]


def _tool_result(payload: dict[str, Any]) -> dict[str, Any]:
    return {
        "content": [{"type": "text", "text": json.dumps(payload, ensure_ascii=False)}],
        "structuredContent": payload,
        "isError": False,
    }


def _call_tool(name: str, arguments: dict[str, Any]) -> dict[str, Any] | None:
    if name == "catalog":
        return _tool_result(run_target({"action": "catalog"}).to_dict())
    if name == "plan_task":
        return _tool_result(run_target({**arguments, "action": "plan"}).to_dict())
    if name == "verify_completion":
        return _tool_result(run_target({**arguments, "action": "verify"}).to_dict())
    return None


def _error(message_id: Any, code: int, message: str) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": message_id, "error": {"code": code, "message": message}}


def handle_message(message: Any) -> dict[str, Any] | None:
    """Handle one JSON-RPC message. Notifications return None."""
    if not isinstance(message, dict) or message.get("jsonrpc") != "2.0":
        return _error(None, -32600, "Invalid Request")
    method = message.get("method")
    message_id = message.get("id")
    is_notification = "id" not in message

    if method == "initialize":
        result = {
            "protocolVersion": message.get("params", {}).get("protocolVersion", PROTOCOL_VERSION),
            "capabilities": {"tools": {}},
            "serverInfo": SERVER_INFO,
        }
    elif method == "notifications/initialized":
        return None
    elif method == "ping":
        result = {}
    elif method == "tools/list":
        result = {"tools": TOOLS}
    elif method == "tools/call":
        params = message.get("params") or {}
        name = params.get("name")
        arguments = params.get("arguments") or {}
        if not isinstance(name, str) or not isinstance(arguments, dict):
            return None if is_notification else _error(message_id, -32602, "Invalid params")
        tool_result = _call_tool(name, arguments)
        if tool_result is None:
            return None if is_notification else _error(message_id, -32602, f"Unknown tool: {name}")
        result = tool_result
    else:
        if is_notification:
            return None
        return _error(message_id, -32601, f"Method not found: {method}")

    if is_notification:
        return None
    return {"jsonrpc": "2.0", "id": message_id, "result": result}


def main() -> int:
    for raw_line in sys.stdin:
        line = raw_line.strip()
        if not line:
            continue
        try:
            message = json.loads(line)
        except json.JSONDecodeError as exc:
            response: dict[str, Any] | None = _error(None, -32700, f"Parse error: {exc}")
        else:
            response = handle_message(message)
        if response is not None:
            sys.stdout.write(json.dumps(response, ensure_ascii=False) + "\n")
            sys.stdout.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
