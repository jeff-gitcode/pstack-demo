"""Tests for the command-line interface and documented exit codes."""

from __future__ import annotations

import json
from pathlib import Path

from pstack_poc.cli import EXIT_BLOCK, EXIT_CLARIFY, EXIT_ERROR, EXIT_OK, main

ROOT = Path(__file__).resolve().parents[1]


def _json_output(capsys) -> dict:
    return json.loads(capsys.readouterr().out)


def _write(tmp_path: Path, payload) -> Path:
    path = tmp_path / "request.json"
    path.write_text(
        payload if isinstance(payload, str) else json.dumps(payload),
        encoding="utf-8",
    )
    return path


def test_catalog_command_returns_zero_and_counts(capsys) -> None:
    assert main(["catalog"]) == EXIT_OK
    output = _json_output(capsys)
    assert output["decision"] == "CATALOG"
    assert output["data"]["catalog"]["counts"]["principles"] == 24


def test_plan_command_returns_zero(capsys) -> None:
    path = ROOT / "data" / "examples" / "feature_plan.json"
    assert main(["plan", "--request", str(path)]) == EXIT_OK
    output = _json_output(capsys)
    assert output["decision"] == "PLAN"
    assert output["data"]["playbook"]["id"] == "feature"


def test_verify_command_passes_with_evidence(capsys) -> None:
    path = ROOT / "data" / "examples" / "verified_completion.json"
    assert main(["verify", "--request", str(path)]) == EXIT_OK
    output = _json_output(capsys)
    assert output["decision"] == "PASS"


def test_verify_command_blocks_with_exit_three(capsys) -> None:
    path = ROOT / "data" / "examples" / "unverified_completion.json"
    assert main(["verify", "--request", str(path)]) == EXIT_BLOCK
    output = _json_output(capsys)
    assert output["decision"] == "BLOCK"


def test_run_command_dispatches_by_completion(capsys) -> None:
    path = ROOT / "data" / "examples" / "verified_completion.json"
    assert main(["run", "--request", str(path)]) == EXIT_OK
    assert _json_output(capsys)["decision"] == "PASS"


def test_explicit_plan_overrides_action_field(capsys, tmp_path) -> None:
    path = _write(
        tmp_path,
        {
            "action": "verify",
            "goal": "Refactor the parser",
            "done_criteria": ["existing tests pass"],
        },
    )
    assert main(["plan", "--request", str(path)]) == EXIT_OK
    assert _json_output(capsys)["decision"] == "PLAN"


def test_clarification_returns_exit_two(capsys, tmp_path) -> None:
    path = _write(tmp_path, {"goal": "Refactor the parser", "done_criteria": []})
    assert main(["plan", "--request", str(path)]) == EXIT_CLARIFY
    assert _json_output(capsys)["decision"] == "CLARIFY"


def test_missing_request_file_returns_exit_one(capsys, tmp_path) -> None:
    assert main(["plan", "--request", str(tmp_path / "missing.json")]) == EXIT_ERROR
    assert "cannot read request file" in capsys.readouterr().err


def test_invalid_json_returns_exit_one(capsys, tmp_path) -> None:
    path = _write(tmp_path, "{bad json")
    assert main(["plan", "--request", str(path)]) == EXIT_ERROR
    assert "not valid JSON" in capsys.readouterr().err


def test_unsupported_environment_mode_returns_exit_one(capsys, monkeypatch) -> None:
    monkeypatch.setenv("PSTACK_MODE", "live")
    assert main(["catalog"]) == EXIT_ERROR
    assert "Unsupported mode" in capsys.readouterr().err


def test_missing_catalog_override_returns_exit_one(capsys, monkeypatch, tmp_path) -> None:
    monkeypatch.setenv("PSTACK_CATALOG", str(tmp_path / "missing.json"))
    assert main(["catalog"]) == EXIT_ERROR
    assert "cannot read catalog" in capsys.readouterr().err
