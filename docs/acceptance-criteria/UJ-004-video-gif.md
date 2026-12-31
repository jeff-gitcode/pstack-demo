# Acceptance Criteria — UJ-004 Video and GIF

- [x] Chapters were recorded from the real dashboard and real Allure report in Chromium.
- [x] `edge-tts` narration was generated locally and muxed as AAC audio.
- [x] Final video is H.264/AAC, 1280×720, 90.84s, 3,113,602 bytes.
- [x] SRT and VTT captions exist with 12 cues each; captions are burned into the video.
- [x] Audio is present and audible (max volume `-5.0 dB`).
- [x] Sampled chapter frames are distinct (6/6 distinct) and no black segments over 0.5s are detected.
- [x] GIF is silent, 1280×720, 4 fps, 22.75s, 3,806,670 bytes.
- [x] `scripts/verify_video.py` reports `16/16 checks passed`.
- [x] `--post-only` rebuild exits 0 and re-verification passes.
