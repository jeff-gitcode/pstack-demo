"""Offline unit tests for the local stdio MCP server handler."""

from __future__ import annotations

import json
from pathlib import Path

from pstack_poc.mcp_server import handle_message

ROOT = Path(__file__).resolve().parents[1]


def _example(name: str) -> dict:
    return json.loads((ROOT / "data" / "examples" / name).read_text(encoding="utf-8"))


def test_initialize_and_initialized_notification() -> None:
    response = handle_message(
        {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {"protocolVersion": "2024-11-05", "capabilities": {}},
        }
    )
    assert response is not None
    assert response["result"]["serverInfo"]["name"] == "pstack-poc"
    assert "tools" in response["result"]["capabilities"]
    assert (
        handle_message({"jsonrpc": "2.0", "method": "notifications/initialized"})
        is None
    )


def test_tools_list_exposes_expected_tools() -> None:
    response = handle_message({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
    assert response is not None
    names = [tool["name"] for tool in response["result"]["tools"]]
    assert names == ["catalog", "plan_task", "verify_completion"]


def test_catalog_tool_call_returns_real_result() -> None:
    response = handle_message(
        {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "catalog", "arguments": {}}}
    )
    assert response is not None
    payload = json.loads(response["result"]["content"][0]["text"])
    assert payload["decision"] == "CATALOG"
    assert payload["data"]["catalog"]["counts"]["principles"] == 24


def test_plan_and_verify_tool_calls() -> None:
    plan = handle_message(
        {
            "jsonrpc": "2.0",
            "id": 4,
            "method": "tools/call",
            "params": {"name": "plan_task", "arguments": _example("feature_plan.json")},
        }
    )
    assert plan is not None
    plan_payload = json.loads(plan["result"]["content"][0]["text"])
    assert plan_payload["decision"] == "PLAN"
    assert plan_payload["data"]["playbook"]["id"] == "feature"

    verify = handle_message(
        {
            "jsonrpc": "2.0",
            "id": 5,
            "method": "tools/call",
            "params": {
                "name": "verify_completion",
                "arguments": _example("unverified_completion.json"),
            },
        }
    )
    assert verify is not None
    verify_payload = json.loads(verify["result"]["content"][0]["text"])
    assert verify_payload["decision"] == "BLOCK"


def test_unknown_tool_and_method_errors() -> None:
    unknown_tool = handle_message(
        {"jsonrpc": "2.0", "id": 6, "method": "tools/call", "params": {"name": "nope", "arguments": {}}}
    )
    assert unknown_tool is not None and unknown_tool["error"]["code"] == -32602
    unknown_method = handle_message({"jsonrpc": "2.0", "id": 7, "method": "does/not/exist"})
    assert unknown_method is not None and unknown_method["error"]["code"] == -32601
