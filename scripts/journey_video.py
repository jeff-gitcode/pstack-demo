#!/usr/bin/env python3
"""Build a narrated, subtitled real-UI walkthrough video and GIF for pstack-demo."""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import shutil
import socket
import subprocess
import sys
import textwrap
import time
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "journey-video"
RAW = OUT / "raw"
AUDIO = OUT / "audio"
NORMALIZED = OUT / "normalized"
FRAMES = OUT / "frames"
ASSETS = ROOT / "assets"
VOICE = "en-US-AriaNeural"

CHAPTERS: tuple[dict[str, Any], ...] = (
    {
        "id": "catalog",
        "title": "Catalog and readiness",
        "sentences": [
            "Welcome to the pstack workflow gate. Every dashboard control invokes the real local CLI.",
            "First, validate the catalog: twenty-four principles, twenty-two playbooks, sixty skills, and two subagents.",
            "Then run the target probe: thirty-two checks across catalog integrity, all twenty-two routes, and the evidence guards.",
        ],
    },
    {
        "id": "plan",
        "title": "Plan a task",
        "sentences": [
            "Here we enter a goal, two checkable done criteria, and local-only constraints.",
            "The router selects the Feature playbook and composes principles, skills, a subagent, and one evidence requirement for every criterion.",
        ],
    },
    {
        "id": "verify",
        "title": "Verify completion",
        "sentences": [
            "Now submit a verified completion packet. Two criteria have complete zero-exit evidence, so the gate returns PASS.",
            "Load the unverified example and the gate returns BLOCK, naming the missing evidence.",
            "Gated playbooks also require explicit human approval; the verifier never relaxes that rule.",
        ],
    },
    {
        "id": "regression",
        "title": "Regression comparison",
        "sentences": [
            "Next, run real regression exports. The faulted candidate must exit one with eleven pass-to-fail regressions.",
            "The reverted candidate must exit zero with no regression.",
        ],
    },
    {
        "id": "allure",
        "title": "Playwright E2E and Allure",
        "sentences": [
            "Finally, inspect the browser evidence. Four Playwright journeys drive this dashboard with real subprocess calls.",
            "The Allure report captures screenshots and Playwright traces, and its single-file build opens without a server.",
        ],
    },
)


def _run(cmd: list[str], *, timeout: int = 600, cwd: Path | None = None, env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    completed = subprocess.run(
        cmd,
        cwd=cwd or ROOT,
        env=env,
        capture_output=True,
        text=True,
        timeout=timeout,
    )
    if completed.returncode != 0:
        tail = (completed.stderr or completed.stdout or "").strip()[-2000:]
        raise RuntimeError(f"command failed ({completed.returncode}): {' '.join(cmd)}\n{tail}")
    return completed


def _duration(path: Path) -> float:
    out = _run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=nw=1:nk=1",
            str(path),
        ],
        timeout=60,
    ).stdout.strip()
    return float(out)


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def _wait_health(port: int, timeout: float = 25.0) -> None:
    deadline = time.monotonic() + timeout
    last_error = ""
    while time.monotonic() < deadline:
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/health", timeout=2) as response:
                if response.status == 200:
                    return
        except Exception as exc:  # noqa: BLE001
            last_error = str(exc)
        time.sleep(0.25)
    raise RuntimeError(f"dashboard did not become healthy on port {port}: {last_error}")


def _srt_ts(seconds: float) -> str:
    millis = int(round(seconds * 1000))
    hours, millis = divmod(millis, 3_600_000)
    minutes, millis = divmod(millis, 60_000)
    secs, millis = divmod(millis, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def _vtt_ts(seconds: float) -> str:
    return _srt_ts(seconds).replace(",", ".")


def _captions(chapters: list[dict[str, Any]]) -> tuple[str, str, int]:
    srt_lines: list[str] = []
    vtt_lines: list[str] = ["WEBVTT", ""]
    index = 1
    cursor = 0.0
    for chapter in chapters:
        sentences = [part.strip() for part in chapter["sentences"] if part.strip()]
        span = float(chapter["duration"]) / max(1, len(sentences))
        for offset, sentence in enumerate(sentences):
            start = cursor + offset * span + 0.05
            end = cursor + (offset + 1) * span - 0.05
            wrapped = "\n".join(textwrap.wrap(sentence, width=84)) or sentence
            srt_lines.extend([str(index), f"{_srt_ts(start)} --> {_srt_ts(end)}", wrapped, ""])
            vtt_lines.extend([f"{_vtt_ts(start)} --> {_vtt_ts(end)}", wrapped, ""])
            index += 1
        cursor += float(chapter["duration"])
    return "\n".join(srt_lines), "\n".join(vtt_lines), index - 1


def _generate_audio(chapters: list[dict[str, Any]]) -> list[dict[str, Any]]:
    AUDIO.mkdir(parents=True, exist_ok=True)
    planned: list[dict[str, Any]] = []
    for chapter in chapters:
        text = " ".join(chapter["sentences"])
        audio_path = AUDIO / f"{chapter['id']}.mp3"
        _run(
            [
                "edge-tts",
                "--voice",
                VOICE,
                "--text",
                text,
                "--write-media",
                str(audio_path),
            ],
            timeout=90,
        )
        if not audio_path.exists() or audio_path.stat().st_size == 0:
            raise RuntimeError(f"edge-tts produced no audio for {chapter['id']}")
        audio_duration = _duration(audio_path)
        duration = round(max(audio_duration + 0.8, 6.0), 2)
        planned.append(
            {
                **chapter,
                "text": text,
                "audio": str(audio_path.relative_to(ROOT)),
                "audio_duration": round(audio_duration, 3),
                "duration": duration,
                "duration_ms": int(round(duration * 1000)),
            }
        )
        print(f"audio {chapter['id']}: {audio_duration:.2f}s -> chapter {duration:.2f}s")
    return planned


def _record_chapters(chapters: list[dict[str, Any]]) -> None:
    report = ROOT / "results" / "allure-single.html"
    if not report.exists():
        raise RuntimeError("results/allure-single.html missing; run `npm run e2e && npm run allure` first")
    node = shutil.which("node")
    if not node:
        raise RuntimeError("node is required for browser chapter recording")
    port = _free_port()
    env = {**os.environ, "PSTACK_UI_PORT": str(port), "PSTACK_MODE": "deterministic"}
    server = subprocess.Popen(
        [sys.executable, str(ROOT / "ui" / "app.py")],
        cwd=ROOT,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    try:
        _wait_health(port)
        record_env = {**env, "PSTACK_UI_BASE_URL": f"http://127.0.0.1:{port}"}
        _run([node, str(ROOT / "scripts" / "record_video_chapters.mjs")], timeout=900, env=record_env)
    finally:
        server.terminate()
        try:
            server.wait(timeout=5)
        except subprocess.TimeoutExpired:
            server.kill()


def _normalize_chapter(chapter: dict[str, Any]) -> Path:
    clip = RAW / f"{chapter['id']}.webm"
    audio = ROOT / chapter["audio"]
    destination = NORMALIZED / f"{chapter['id']}.mp4"
    duration = float(chapter["duration"])
    if not clip.exists():
        raise RuntimeError(f"raw clip missing: {clip}")
    NORMALIZED.mkdir(parents=True, exist_ok=True)
    graph = (
        "[0:v]scale=1280:720:force_original_aspect_ratio=decrease,"
        "pad=1280:720:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=25,format=yuv420p,"
        "tpad=stop_mode=clone:stop_duration=4,trim=duration="
        f"{duration},setpts=PTS-STARTPTS[v];"
        "[1:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,"
        f"apad=pad_dur=4,atrim=duration={duration},asetpts=PTS-STARTPTS[a]"
    )
    _run(
        [
            "ffmpeg",
            "-y",
            "-hide_banner",
            "-loglevel",
            "error",
            "-i",
            str(clip),
            "-i",
            str(audio),
            "-filter_complex",
            graph,
            "-map",
            "[v]",
            "-map",
            "[a]",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "22",
            "-pix_fmt",
            "yuv420p",
            "-r",
            "25",
            "-c:a",
            "aac",
            "-b:a",
            "128k",
            "-ar",
            "48000",
            "-ac",
            "2",
            "-t",
            f"{duration}",
            "-movflags",
            "+faststart",
            str(destination),
        ],
        timeout=240,
    )
    return destination


def _postprocess(chapters: list[dict[str, Any]]) -> dict[str, Any]:
    captions_srt, captions_vtt, caption_count = _captions(chapters)
    srt_path = OUT / "captions.srt"
    vtt_path = OUT / "captions.vtt"
    srt_path.write_text(captions_srt + "\n", encoding="utf-8")
    vtt_path.write_text(captions_vtt + "\n", encoding="utf-8")

    normalized = [_normalize_chapter(chapter) for chapter in chapters]
    concat_list = OUT / "concat.txt"
    concat_list.write_text(
        "\n".join(f"file '{path.as_posix()}'" for path in normalized) + "\n",
        encoding="utf-8",
    )
    combined = OUT / "combined.mp4"
    _run(
        [
            "ffmpeg",
            "-y",
            "-hide_banner",
            "-loglevel",
            "error",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(concat_list),
            "-c",
            "copy",
            str(combined),
        ],
        timeout=180,
    )

    final_video = OUT / "video.mp4"
    relative_srt = srt_path.relative_to(ROOT).as_posix()
    style = (
        "subtitles="
        + relative_srt
        + ":force_style='FontName=DejaVu Sans,FontSize=16,PrimaryColour=&H00FFFFFF,"
        "OutlineColour=&H00000000,BorderStyle=1,Outline=1,Shadow=0,MarginV=22,Alignment=2'"
    )
    _run(
        [
            "ffmpeg",
            "-y",
            "-hide_banner",
            "-loglevel",
            "error",
            "-i",
            str(combined),
            "-vf",
            style,
            "-c:v",
            "libx264",
            "-preset",
            "medium",
            "-crf",
            "22",
            "-pix_fmt",
            "yuv420p",
            "-r",
            "25",
            "-c:a",
            "copy",
            "-movflags",
            "+faststart",
            str(final_video),
        ],
        timeout=300,
    )

    ASSETS.mkdir(parents=True, exist_ok=True)
    gif_path = ASSETS / "user-journey.gif"
    palette = OUT / "palette.png"
    _run(
        [
            "ffmpeg",
            "-y",
            "-hide_banner",
            "-loglevel",
            "error",
            "-i",
            str(final_video),
            "-vf",
            "setpts=PTS/4,fps=4,scale=1280:720:flags=lanczos,palettegen=max_colors=256:stats_mode=diff",
            str(palette),
        ],
        timeout=180,
    )
    _run(
        [
            "ffmpeg",
            "-y",
            "-hide_banner",
            "-loglevel",
            "error",
            "-i",
            str(final_video),
            "-i",
            str(palette),
            "-lavfi",
            "setpts=PTS/4,fps=4,scale=1280:720:flags=lanczos[x];[x][1:v]"
            "paletteuse=dither=bayer:bayer_scale=5:diff_mode=rectangle",
            "-loop",
            "0",
            str(gif_path),
        ],
        timeout=240,
    )

    return {
        "video": str(final_video.relative_to(ROOT)),
        "video_bytes": final_video.stat().st_size,
        "video_duration": round(_duration(final_video), 3),
        "captions_srt": str(srt_path.relative_to(ROOT)),
        "captions_vtt": str(vtt_path.relative_to(ROOT)),
        "caption_count": caption_count,
        "gif": str(gif_path.relative_to(ROOT)),
        "gif_bytes": gif_path.stat().st_size,
        "gif_duration": round(_duration(gif_path), 3),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Record or rebuild the pstack journey video and GIF.")
    parser.add_argument("--post-only", action="store_true", help="Rebuild captions, muxed video, and GIF from existing raw/audio assets")
    args = parser.parse_args(argv)

    OUT.mkdir(parents=True, exist_ok=True)
    manifest_path = OUT / "manifest.json"
    chapters: list[dict[str, Any]]
    if args.post_only:
        if not manifest_path.exists():
            print("ERROR: manifest.json missing; run without --post-only first", file=sys.stderr)
            return 1
        chapters = json.loads(manifest_path.read_text(encoding="utf-8"))["chapters"]
        print(f"post-only: reusing {len(chapters)} chapters")
    else:
        chapters = _generate_audio(CHAPTERS)
        manifest = {
            "voice": VOICE,
            "post_only": False,
            "chapters": chapters,
            "status": "planned",
        }
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        _record_chapters(chapters)
        print("recorded browser chapters")

    outputs = _postprocess(chapters)
    manifest = {
        "voice": VOICE,
        "post_only": args.post_only,
        "chapters": chapters,
        "outputs": outputs,
        "status": "complete",
    }
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(outputs, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
