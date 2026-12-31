# Video and GIF Evidence

- **Scope:** optional walkthrough layer approved for `pstack-demo`.
- **Generator:** `scripts/journey_video.py` (orchestration, TTS, ffmpeg, GIF) + `scripts/record_video_chapters.mjs` (real Chromium recording via Playwright).
- **Narration voice:** `en-US-AriaNeural` via `edge-tts 7.4.2`.
- **Rendering:** 1280×720, 25 fps H.264/AAC MP4; burned-in subtitles via ffmpeg `subtitles`/libass; GIF via `palettegen`/`paletteuse`.

## Observed outputs

| Artifact | Observed |
|---|---|
| `results/journey-video/video.mp4` | 3,113,602 bytes; 90.84s; 1280×720; H.264 + AAC; max volume -5.0 dB; 0 black segments |
| `results/journey-video/captions.srt` | 12 cues, burned into final video |
| `results/journey-video/captions.vtt` | 12 cues |
| `results/journey-video/manifest.json` | 5 chapters; voice, durations, audio, outputs |
| `assets/user-journey.gif` | 3,806,670 bytes; 22.75s; 1280×720; 4 fps; silent; committed |
| `results/journey-video/verification.json` | `16/16 checks passed` |
| Verification sampled frames | 6/6 distinct chapter hashes; saved under `results/journey-video/verification-frames/` |

## Commands

```bash
uv run python scripts/journey_video.py
uv run python scripts/verify_video.py
uv run python scripts/journey_video.py --post-only
uv run python scripts/verify_video.py
```

The `--post-only` path reuses `manifest.json`, `raw/*.webm`, and `audio/*.mp3` to rebuild captions, normalized clips, the muxed MP4, and the GIF. Observed: exit `0` in ~9s; re-verification `16/16`.

## Chapters

1. Catalog and readiness
2. Plan a task
3. Verify completion
4. Regression comparison
5. Playwright E2E and Allure

## Limits

- Media generation is local-only; no hosted media run was observed.
- GIF is a 4× time-lapse of the 90.84s video at native 1280×720/4 fps.
- No claim is made that every frame was manually viewed; verification uses ffprobe, ffmpeg volumedetect/blackdetect, caption counts, and distinct sampled frames.
