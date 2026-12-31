#!/usr/bin/env python3
"""Verify the rendered walkthrough video, captions, audio, frames, and GIF."""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "journey-video"
VIDEO = OUT / "video.mp4"
GIF = ROOT / "assets" / "user-journey.gif"
SRT = OUT / "captions.srt"
VTT = OUT / "captions.vtt"
MANIFEST = OUT / "manifest.json"
REPORT = OUT / "verification.json"


def _run(cmd: list[str], *, timeout: int = 240) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=timeout)


def _probe(path: Path) -> dict:
    result = _run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration,size:stream=codec_type,codec_name,width,height,r_frame_rate,avg_frame_rate,nb_frames",
            "-of",
            "json",
            str(path),
        ]
    )
    if result.returncode != 0:
        raise RuntimeError(f"ffprobe failed for {path}: {result.stderr}")
    return json.loads(result.stdout)


def _frame_hash(timestamp: float) -> str:
    result = subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-hide_banner",
            "-loglevel",
            "error",
            "-ss",
            f"{timestamp:.3f}",
            "-i",
            str(VIDEO),
            "-frames:v",
            "1",
            "-f",
            "md5",
            "-",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=60,
    )
    return result.stdout.strip()


def main() -> int:
    checks: dict[str, bool] = {}
    errors: list[str] = []

    def check(name: str, condition: bool, detail: str) -> None:
        checks[name] = bool(condition)
        if not condition:
            errors.append(f"{name}: {detail}")

    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    chapters = manifest["chapters"]
    video_probe = _probe(VIDEO)
    streams = video_probe["streams"]
    vstream = next((s for s in streams if s.get("codec_type") == "video"), {})
    astream = next((s for s in streams if s.get("codec_type") == "audio"), {})
    video_duration = float(video_probe["format"]["duration"])
    expected_duration = sum(float(c["duration"]) for c in chapters)

    check("video_exists", VIDEO.is_file(), str(VIDEO))
    check("video_1280x720", vstream.get("width") == 1280 and vstream.get("height") == 720, str(vstream))
    check("video_codec_h264", vstream.get("codec_name") == "h264", str(vstream.get("codec_name")))
    check("audio_codec_aac", astream.get("codec_name") == "aac", str(astream.get("codec_name")))
    check(
        "duration_matches_chapters",
        abs(video_duration - expected_duration) <= 2.0,
        f"video={video_duration:.2f}s expected={expected_duration:.2f}s",
    )

    srt_text = SRT.read_text(encoding="utf-8") if SRT.exists() else ""
    vtt_text = VTT.read_text(encoding="utf-8") if VTT.exists() else ""
    srt_count = len(re.findall(r"-->", srt_text))
    vtt_count = len(re.findall(r"-->", vtt_text))
    caption_count = int(manifest["outputs"]["caption_count"])
    check("captions_srt_count", srt_count == caption_count and srt_count >= len(chapters), f"{srt_count} vs {caption_count}")
    check("captions_vtt_count", vtt_count == caption_count, f"{vtt_count} vs {caption_count}")

    frames_dir = OUT / "verification-frames"
    frames_dir.mkdir(parents=True, exist_ok=True)
    sampled: list[dict[str, object]] = []
    cursor = 0.0
    for chapter in chapters:
        mid = cursor + float(chapter["duration"]) / 2
        mid = min(mid, max(0.0, video_duration - 0.5))
        _run(
            [
                "ffmpeg",
                "-y",
                "-hide_banner",
                "-loglevel",
                "error",
                "-ss",
                f"{mid:.3f}",
                "-i",
                str(VIDEO),
                "-frames:v",
                "1",
                str(frames_dir / f"{chapter['id']}.png"),
            ]
        )
        sampled.append({"chapter": chapter["id"], "timestamp": round(mid, 3), "md5": _frame_hash(mid)})
        cursor += float(chapter["duration"])
    unique_hashes = {item["md5"] for item in sampled if item["md5"]}
    check("distinct_sampled_frames", len(unique_hashes) >= 4, f"{len(unique_hashes)} distinct of {len(sampled)}")

    volume_result = _run(["ffmpeg", "-hide_banner", "-i", str(VIDEO), "-af", "volumedetect", "-f", "null", "-"])
    max_volume_match = re.search(r"max_volume:\s*(-?[0-9.]+) dB", volume_result.stderr)
    max_volume = float(max_volume_match.group(1)) if max_volume_match else None
    check("audio_present_and_audible", max_volume is not None and max_volume > -45.0, f"max_volume={max_volume}")

    black_result = _run(
        ["ffmpeg", "-hide_banner", "-i", str(VIDEO), "-vf", "blackdetect=d=0.5:pix_th=0.10", "-an", "-f", "null", "-"]
    )
    black_events = re.findall(r"black_start:([0-9.]+)", black_result.stderr)
    check("no_black_segments_over_half_second", len(black_events) == 0, f"events={black_events}")

    gif_probe = _probe(GIF)
    gstreams = gif_probe["streams"]
    gv = next((s for s in gstreams if s.get("codec_type") == "video"), {})
    gif_duration = float(gif_probe["format"]["duration"])
    gif_fps = gv.get("avg_frame_rate", "0/1")
    check("gif_1280x720", gv.get("width") == 1280 and gv.get("height") == 720, str(gv))
    check("gif_codec", gv.get("codec_name") == "gif", str(gv.get("codec_name")))
    check("gif_4fps", gif_fps in {"4/1", "4.0/1"}, str(gif_fps))
    check("gif_duration", gif_duration >= 10.0, f"{gif_duration:.2f}s")
    check("gif_silent", not any(s.get("codec_type") == "audio" for s in gstreams), str(gstreams))
    check("gif_size_reasonable", GIF.stat().st_size <= 10 * 1024 * 1024, f"{GIF.stat().st_size} bytes")

    report = {
        "passed": not errors,
        "checks": checks,
        "errors": errors,
        "video": {
            "path": str(VIDEO.relative_to(ROOT)),
            "bytes": VIDEO.stat().st_size,
            "duration": round(video_duration, 3),
            "width": vstream.get("width"),
            "height": vstream.get("height"),
            "video_codec": vstream.get("codec_name"),
            "audio_codec": astream.get("codec_name"),
            "max_volume_db": max_volume,
            "black_events": black_events,
        },
        "captions": {"srt": srt_count, "vtt": vtt_count, "manifest_count": caption_count},
        "frames": {"distinct": len(unique_hashes), "sampled": sampled},
        "gif": {
            "path": str(GIF.relative_to(ROOT)),
            "bytes": GIF.stat().st_size,
            "duration": round(gif_duration, 3),
            "width": gv.get("width"),
            "height": gv.get("height"),
            "fps": gif_fps,
            "silent": True,
        },
        "post_only_manifest": bool(manifest.get("post_only")),
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("passed", "video", "captions", "gif")}, indent=2))
    if errors:
        for error in errors:
            print("FAIL", error)
        return 1
    print(f"video verification: {sum(checks.values())}/{len(checks)} checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
