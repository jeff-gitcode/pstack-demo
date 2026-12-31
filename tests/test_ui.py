"""Offline integration tests for the local dashboard HTTP backend."""

from __future__ import annotations

import json
import threading
import urllib.request
from pathlib import Path

import pytest

from ui.app import make_server

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def dashboard_url():
    server = make_server(port=0)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    host, port = server.server_address[:2]
    try:
        yield f"http://{host}:{port}"
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=3)


def _get(url: str) -> dict:
    with urllib.request.urlopen(url, timeout=20) as response:
        return json.loads(response.read().decode("utf-8"))


def _post(url: str, payload: dict) -> dict:
    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.loads(response.read().decode("utf-8"))


def _example(name: str) -> dict:
    return json.loads((ROOT / "data" / "examples" / name).read_text(encoding="utf-8"))


def test_health_endpoint(dashboard_url) -> None:
    assert _get(dashboard_url + "/health") == {
        "status": "ok",
        "service": "pstack-dashboard",
        "read_only": True,
    }


def test_catalog_endpoint_runs_real_cli(dashboard_url) -> None:
    result = _post(dashboard_url + "/api/catalog", {})
    assert result["ok"] is True
    assert result["exit_code"] == 0
    assert result["output"]["decision"] == "CATALOG"
    assert result["output"]["data"]["catalog"]["counts"] == {
        "principles": 24,
        "playbooks": 22,
        "skills": 60,
        "subagents": 2,
    }


def test_plan_endpoint_routes_real_request(dashboard_url) -> None:
    result = _post(dashboard_url + "/api/plan", _example("feature_plan.json"))
    assert result["exit_code"] == 0
    assert result["output"]["decision"] == "PLAN"
    assert result["output"]["data"]["playbook"]["id"] == "feature"


def test_verify_endpoint_passes_and_blocks(dashboard_url) -> None:
    passed = _post(dashboard_url + "/api/verify", _example("verified_completion.json"))
    assert passed["exit_code"] == 0
    assert passed["output"]["decision"] == "PASS"

    blocked = _post(dashboard_url + "/api/verify", _example("unverified_completion.json"))
    assert blocked["exit_code"] == 3
    assert blocked["output"]["decision"] == "BLOCK"
    assert blocked["output"]["data"]["verification"]["gaps"][0]["reason"] == "missing_evidence"


def test_example_endpoint_loads_repo_fixture(dashboard_url) -> None:
    result = _get(dashboard_url + "/api/examples/verified_completion.json")
    assert result["name"] == "verified_completion.json"
    assert result["request"] == _example("verified_completion.json")


def test_regression_endpoint_runs_exports_and_compares(dashboard_url) -> None:
    result = _post(dashboard_url + "/api/regression", {})
    assert result["exit_code"] == 0
    assert result["faulted_regression"] is True
    assert result["reverted_clean"] is True
    assert [step["name"] for step in result["steps"]] == [
        "prepare_regression_demo",
        "compare_faulted",
        "compare_reverted",
    ]
