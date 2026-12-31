"""Optional local-only Ollama live review layer for pstack plans and evidence."""

from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
from typing import Any

DEFAULT_OLLAMA_URL = "http://127.0.0.1:11434"
DEFAULT_LIVE_MODEL = "qwen2.5:7b"
REVIEW_KEYS = {"summary": str, "risks": list, "verification_focus": list, "proceed": bool}
AUDIT_KEYS = {"summary": str, "missing_evidence": list, "policy_preserved": bool}


class LiveModelError(RuntimeError):
    """The optional local model path is unavailable or returned invalid data."""


def live_config() -> dict[str, str]:
    return {
        "url": (os.getenv("PSTACK_OLLAMA_URL") or DEFAULT_OLLAMA_URL).rstrip("/"),
        "model": (os.getenv("PSTACK_LIVE_MODEL") or DEFAULT_LIVE_MODEL).strip(),
    }


def _request_json(method: str, url: str, payload: dict[str, Any] | None, timeout: int) -> dict[str, Any]:
    data = None
    headers = {"Accept": "application/json"}
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    request = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return json.loads(response.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError) as exc:
        raise LiveModelError(f"local Ollama request failed for {url}: {exc}") from exc


def list_local_models(timeout: int = 10) -> list[str]:
    config = live_config()
    payload = _request_json("GET", f"{config['url']}/api/tags", None, timeout)
    return sorted(str(model.get("name", "")) for model in payload.get("models", []) if model.get("name"))


def _parse_structured(raw: str, required: dict[str, type], label: str) -> dict[str, Any]:
    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise LiveModelError(f"{label} returned non-JSON output: {raw[:300]!r}") from exc
    if not isinstance(parsed, dict):
        raise LiveModelError(f"{label} must return a JSON object")
    for key, expected in required.items():
        value = parsed.get(key)
        if not isinstance(value, expected):
            raise LiveModelError(f"{label} field {key!r} expected {expected.__name__}, got {type(value).__name__}")
    if not str(parsed["summary"]).strip():
        raise LiveModelError(f"{label} summary must be non-empty")
    for list_key in ("risks", "verification_focus"):
        if list_key in parsed:
            if not parsed[list_key] or not all(isinstance(item, str) and item.strip() for item in parsed[list_key]):
                raise LiveModelError(f"{label} field {list_key!r} must be a non-empty list of strings")
    if "missing_evidence" in parsed:
        value = parsed["missing_evidence"]
        if not isinstance(value, list) or not all(isinstance(item, str) and item.strip() for item in value):
            raise LiveModelError(f"{label} field 'missing_evidence' must be a list of strings")
    return parsed


def _generate_json(prompt: str, *, label: str, timeout: int = 180) -> dict[str, Any]:
    config = live_config()
    payload = {
        "model": config["model"],
        "prompt": prompt,
        "stream": False,
        "format": "json",
        "options": {"temperature": 0, "seed": 42, "num_predict": 320},
    }
    started = time.monotonic()
    response = _request_json("POST", f"{config['url']}/api/generate", payload, timeout)
    latency_ms = int((time.monotonic() - started) * 1000)
    raw = response.get("response", "")
    if not isinstance(raw, str) or not raw.strip():
        raise LiveModelError(f"{label} returned an empty response")
    parsed = _parse_structured(raw, REVIEW_KEYS if label == "plan reviewer" else AUDIT_KEYS, label)
    return {
        "model": config["model"],
        "latency_ms": latency_ms,
        "eval_count": response.get("eval_count"),
        "total_duration_ns": response.get("total_duration"),
        "structured": parsed,
    }


def live_review_plan(plan: dict[str, Any]) -> dict[str, Any]:
    prompt = (
        "You are a local planning reviewer for a pstack workflow gate. Review the plan without changing its "
        "playbook, evidence contract, or human gates. Return strict JSON only with keys: summary (string), "
        "risks (non-empty array of strings), verification_focus (non-empty array of strings), proceed (boolean).\n\n"
        "PLAN:\n"
        + json.dumps(plan, ensure_ascii=False, sort_keys=True)
    )
    return _generate_json(prompt, label="plan reviewer")


def live_audit_completion(request: dict[str, Any], result: Any) -> dict[str, Any]:
    if hasattr(result, "decision") and hasattr(result, "data"):
        decision = result.decision
        answer = result.answer
        gaps = result.data.get("verification", {}).get("gaps", [])
    elif isinstance(result, dict):
        decision = result.get("decision")
        answer = result.get("answer")
        gaps = result.get("data", {}).get("verification", {}).get("gaps", [])
    else:
        raise LiveModelError("evidence auditor requires TargetOutput or dict result")
    prompt = (
        "You are a local evidence auditor for a pstack workflow gate. Do not override the deterministic gate. "
        "Audit whether the submitted evidence appears complete and preserve the recorded decision. Return strict "
        "JSON only with keys: summary (string), missing_evidence (non-empty array of strings), policy_preserved "
        "(boolean).\n\nREQUEST:\n"
        + json.dumps(request, ensure_ascii=False, sort_keys=True)
        + "\n\nDETERMINISTIC_RESULT:\n"
        + json.dumps(
            {"decision": decision, "answer": answer, "gaps": gaps},
            ensure_ascii=False,
            sort_keys=True,
        )
    )
    return _generate_json(prompt, label="evidence auditor")
