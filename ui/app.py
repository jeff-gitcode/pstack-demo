#!/usr/bin/env python3
"""Local pstack dashboard backed by real CLI subprocesses."""

from __future__ import annotations

import json
import os
import shlex
import subprocess
import sys
import tempfile
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
INDEX = Path(__file__).resolve().parent / "index.html"
EXAMPLES = ROOT / "data" / "examples"
EXAMPLE_NAMES = ("verified_completion.json", "unverified_completion.json")
MAX_BODY_BYTES = 1_000_000


def _display_command(args: list[str]) -> str:
    rendered = " ".join(shlex.quote(part) for part in args[1:])
    return f"uv run python {rendered}"


def _parse_json(text: str) -> Any | None:
    try:
        return json.loads(text)
    except (TypeError, json.JSONDecodeError):
        return None


def run_python(args: list[str], *, timeout: int = 120) -> dict[str, Any]:
    """Run a real local Python subprocess from the repo root."""
    command = [sys.executable, *args]
    started = time.monotonic()
    env = {**os.environ, "PSTACK_MODE": "deterministic", "PYTHONUNBUFFERED": "1"}
    try:
        completed = subprocess.run(
            command,
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=timeout,
            env=env,
        )
        exit_code: int | None = completed.returncode
        stdout = completed.stdout
        stderr = completed.stderr
    except subprocess.TimeoutExpired as exc:
        exit_code = None
        stdout = exc.stdout.decode() if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        stderr = f"command timed out after {timeout}s"
    duration_ms = int((time.monotonic() - started) * 1000)
    return {
        "command": _display_command(command),
        "exit_code": exit_code,
        "duration_ms": duration_ms,
        "stdout": stdout,
        "stderr": stderr,
        "output": _parse_json(stdout),
    }


def run_cli_with_request(action: str, payload: dict[str, Any]) -> dict[str, Any]:
    """Write a temporary request file and invoke the real CLI subcommand."""
    request_dir = ROOT / "results" / "ui-requests"
    request_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        mode="w",
        suffix=".json",
        prefix=f"{action}-",
        dir=request_dir,
        delete=False,
        encoding="utf-8",
    ) as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=2)
        request_path = Path(handle.name)
    try:
        return run_python(
            ["-m", "pstack_poc", action, "--request", str(request_path)],
        )
    finally:
        request_path.unlink(missing_ok=True)


def run_catalog() -> dict[str, Any]:
    return run_python(["-m", "pstack_poc", "catalog"])


def run_probe() -> dict[str, Any]:
    return run_python(["scripts/probe_target.py"])


def run_regression() -> dict[str, Any]:
    prepare = run_python(["scripts/prepare_regression_demo.py"], timeout=180)
    steps: list[dict[str, Any]] = [{"name": "prepare_regression_demo", **prepare}]
    faulted: dict[str, Any] | None = None
    reverted: dict[str, Any] | None = None
    if prepare["exit_code"] == 0:
        faulted = run_python(
            [
                "scripts/compare_runs.py",
                "results/regression-demo/baseline.json",
                "results/regression-demo/faulted.json",
            ]
        )
        reverted = run_python(
            [
                "scripts/compare_runs.py",
                "results/regression-demo/baseline.json",
                "results/regression-demo/reverted.json",
            ]
        )
        steps.append({"name": "compare_faulted", **faulted})
        steps.append({"name": "compare_reverted", **reverted})
    return {
        "command": "uv run python scripts/prepare_regression_demo.py + compare_runs.py",
        "exit_code": 0 if prepare["exit_code"] == 0 else prepare["exit_code"],
        "duration_ms": sum(step["duration_ms"] for step in steps),
        "stdout": "\n".join(
            f"[{step['name']}] exit={step['exit_code']}\n{step.get('stdout', '')}"
            for step in steps
        ),
        "stderr": "\n".join(step.get("stderr", "") for step in steps if step.get("stderr")),
        "steps": steps,
        "faulted_regression": bool(faulted and faulted["exit_code"] == 1),
        "reverted_clean": bool(reverted and reverted["exit_code"] == 0),
    }


class DashboardHandler(BaseHTTPRequestHandler):
    server_version = "pstack-dashboard/0.2"

    def log_message(self, fmt: str, *args: object) -> None:  # noqa: A003
        sys.stderr.write(f"[ui] {fmt % args}\n")

    def _send_json(self, payload: Any, status: int = 200) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _send_file(self, path: Path, content_type: str) -> None:
        body = path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _read_json_body(self) -> dict[str, Any] | None:
        try:
            length = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            self._send_json({"error": "invalid Content-Length"}, status=400)
            return None
        if length > MAX_BODY_BYTES:
            self._send_json({"error": "request body too large"}, status=413)
            return None
        raw = self.rfile.read(length) if length else b"{}"
        try:
            payload = json.loads(raw.decode("utf-8") or "{}")
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            self._send_json({"error": f"invalid JSON body: {exc}"}, status=400)
            return None
        if not isinstance(payload, dict):
            self._send_json({"error": "JSON body must be an object"}, status=400)
            return None
        return payload

    def do_GET(self) -> None:  # noqa: N802
        path = urlparse(self.path).path
        if path in ("/", "/dashboard"):
            self._send_file(INDEX, "text/html; charset=utf-8")
            return
        if path == "/health":
            self._send_json({"status": "ok", "service": "pstack-dashboard", "read_only": True})
            return
        if path.startswith("/api/examples/"):
            name = path.removeprefix("/api/examples/")
            if name not in EXAMPLE_NAMES:
                self._send_json({"error": "unknown example"}, status=404)
                return
            try:
                request = json.loads((EXAMPLES / name).read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError) as exc:
                self._send_json({"error": f"example unavailable: {exc}"}, status=500)
                return
            self._send_json({"name": name, "request": request})
            return
        self._send_json({"error": "not found"}, status=404)

    def do_POST(self) -> None:  # noqa: N802
        path = urlparse(self.path).path
        payload = self._read_json_body()
        if payload is None:
            return
        try:
            if path == "/api/catalog":
                result = run_catalog()
            elif path == "/api/probe":
                result = run_probe()
            elif path == "/api/plan":
                result = run_cli_with_request("plan", payload)
            elif path == "/api/verify":
                result = run_cli_with_request("verify", payload)
            elif path == "/api/regression":
                result = run_regression()
            else:
                self._send_json({"error": "not found"}, status=404)
                return
        except OSError as exc:
            self._send_json({"error": f"subprocess error: {exc}"}, status=500)
            return
        ok = result.get("exit_code") is not None
        self._send_json({"ok": ok, **result})


def make_server(port: int | None = None, host: str = "127.0.0.1") -> ThreadingHTTPServer:
    if port is None:
        from pstack_poc.config import get_ui_port

        port = get_ui_port()
    return ThreadingHTTPServer((host, port), DashboardHandler)


def main() -> int:
    server = make_server()
    host, port = server.server_address[:2]
    print(f"pstack dashboard: http://{host}:{port}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
