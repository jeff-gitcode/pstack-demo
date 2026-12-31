#!/usr/bin/env python3
"""Probe the local pstack stdio MCP server with real JSON-RPC requests."""

from __future__ import annotations

import json
import select
import subprocess
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]


def _example(name: str) -> dict[str, Any]:
    return json.loads((ROOT / "data" / "examples" / name).read_text(encoding="utf-8"))


def _send(proc: subprocess.Popen[str], message: dict[str, Any]) -> None:
    assert proc.stdin is not None
    proc.stdin.write(json.dumps(message) + "\n")
    proc.stdin.flush()


def _recv(proc: subprocess.Popen[str], timeout: float = 20.0) -> dict[str, Any]:
    assert proc.stdout is not None
    ready, _, _ = select.select([proc.stdout], [], [], timeout)
    if not ready:
        raise RuntimeError("timed out waiting for MCP response")
    line = proc.stdout.readline()
    if not line:
        raise RuntimeError("MCP server closed stdout")
    return json.loads(line)


def main() -> int:
    proc = subprocess.Popen(
        [sys.executable, "-m", "pstack_poc.mcp_server"],
        cwd=ROOT,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    checks: list[str] = []
    failures: list[str] = []

    def expect(condition: bool, name: str) -> None:
        (checks if condition else failures).append(name)

    try:
        _send(proc, {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2024-11-05", "capabilities": {}, "clientInfo": {"name": "probe", "version": "0.1"}}})
        init = _recv(proc)
        expect(init.get("result", {}).get("serverInfo", {}).get("name") == "pstack-poc", "initialize serverInfo")
        expect("tools" in init.get("result", {}).get("capabilities", {}), "initialize tools capability")
        _send(proc, {"jsonrpc": "2.0", "method": "notifications/initialized"})

        _send(proc, {"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        names = [tool["name"] for tool in _recv(proc).get("result", {}).get("tools", [])]
        expect(names == ["catalog", "plan_task", "verify_completion"], f"tools/list names: {names}")

        def call_tool(message_id: int, name: str, arguments: dict[str, Any]) -> dict[str, Any]:
            _send(proc, {"jsonrpc": "2.0", "id": message_id, "method": "tools/call", "params": {"name": name, "arguments": arguments}})
            response = _recv(proc)
            content = response.get("result", {}).get("content", [])
            return json.loads(content[0]["text"]) if content else {}

        catalog = call_tool(3, "catalog", {})
        expect(catalog.get("decision") == "CATALOG", "tools/call catalog decision")
        expect(catalog.get("data", {}).get("catalog", {}).get("counts", {}).get("playbooks") == 22, "tools/call catalog count")

        plan = call_tool(4, "plan_task", _example("feature_plan.json"))
        expect(plan.get("decision") == "PLAN", "tools/call plan decision")
        expect(plan.get("data", {}).get("playbook", {}).get("id") == "feature", "tools/call plan playbook")

        verified = call_tool(5, "verify_completion", _example("verified_completion.json"))
        expect(verified.get("decision") == "PASS", "tools/call verify PASS")
        unverified = call_tool(6, "verify_completion", _example("unverified_completion.json"))
        expect(unverified.get("decision") == "BLOCK", "tools/call verify BLOCK")

        _send(proc, {"jsonrpc": "2.0", "id": 7, "method": "tools/call", "params": {"name": "unknown_tool", "arguments": {}}})
        unknown = _recv(proc)
        expect(unknown.get("error", {}).get("code") == -32602, "unknown tool returns JSON-RPC error")
    except Exception as exc:  # noqa: BLE001
        failures.append(f"probe exception: {exc}")
    finally:
        if proc.stdin:
            proc.stdin.close()
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()

    out = ROOT / "results" / "mcp" / "probe.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(
        json.dumps({"passed": len(checks), "failed": len(failures), "failures": failures}, indent=2) + "\n",
        encoding="utf-8",
    )
    total = len(checks) + len(failures)
    print(f"mcp probe: {len(checks)}/{total} checks passed")
    for failure in failures:
        print(f"FAIL {failure}")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
