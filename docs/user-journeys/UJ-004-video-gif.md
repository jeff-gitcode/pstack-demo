# UJ-004 — Narrated Walkthrough Video and GIF

- **Actor:** reviewer wanting a re-playable tour of the dashboard and Allure evidence.
- **Goal:** record the real UI with chaptered narration, burned captions, verified media, and a README GIF.
- **Preconditions:** dashboard dependencies installed; `results/allure-single.html` exists; `edge-tts`, `ffmpeg`, `ffprobe`, Chromium available.

## Flow

| Step | Exact command | Expected result | Observed |
|---|---|---|---|
| 1 | `uv run python scripts/journey_video.py` | TTS audio, real browser chapter clips, 1280×720 H.264/AAC MP4, SRT/VTT, GIF | 90.84s video; 12 captions; 3.8 MB GIF |
| 2 | `uv run python scripts/verify_video.py` | Media/frame/audio/GIF checks pass | `16/16 checks passed` |
| 3 | `uv run python scripts/journey_video.py --post-only` | Rebuild captions/mux/GIF from existing raw + audio assets | exit `0` in ~9s |

## Chapters

| Chapter | Story |
|---|---|
| Catalog and readiness | Catalog counts, probe 32/32 |
| Plan a task | Feature plan form and evidence contract |
| Verify completion | PASS example, BLOCK example, human-gate rule |
| Regression comparison | Faulted vs reverted real compare outputs |
| Playwright E2E and Allure | Real single-file Allure report in Chromium |

## Evidence

`results/journey-video/video.mp4`, `captions.srt`, `captions.vtt`, `manifest.json`, `verification.json`, `frames/`, `verification-frames/`, `raw/`, `normalized/` (generated); `assets/user-journey.gif` (committed).
