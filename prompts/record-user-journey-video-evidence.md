# Reusable Prompt — Record Narrated Walkthrough Video and GIF Evidence

Use this prompt only when video/GIF evidence is explicitly in scope and a real UI/evidence artifacts exist.

## Copy-paste prompt

```text
Use jeff-explore-code-skill to implement or record narrated, subtitled journey evidence video and GIF for this repository.

INPUTS
- Repository: <REPO_PATH_OR_URL>
- Real UI/start command and recorded journey/E2E evidence: <paths/commands>
- Output directory: <results/journey-video/ | assets/>
- Target narrative/captions/voice requirements: <...>
- Required output: <MP4 | captions | GIF | manifest>

IMPLEMENTATION AND VERIFICATION
1. Inspect the actual UI/evidence and existing scripts first; do not invent footage or results. Show the real UI, dashboard, and tooling directly during the user journey — never terminal logs, static evidence cards, or synthesized JSON pages as a stand-in for live UI.
2. Record real browser execution at 1280×720 or 1920×1080; include UI chapters, report/evidence tour, and real screenshots/artifacts. Keep burned-in captions compact (about 12 pt at 720p, bottom margin) so the live UI/dashboard/tooling remains unobstructed; API responses appear only as supporting views.
3. Build timed captions (SRT/VTT), narration (local TTS if approved; note network requirement), and ffmpeg H.264/AAC mux with burned subtitles if requested.
4. Apply verified capture practices: full-page scroll handling for tall pages; readable subtitle band measurement; time-lapse only long waits while retaining real interaction footage; decode/filter concat for mixed containers; trim trailing static tails.
5. Verify with ffprobe/audio/frame checks: duration, resolution, codecs, audio track, caption count, distinct frames/audio, minimum duration, file size. Generate manifest/index/summary as requested.
6. Convert MP4 to GIF with palette generation/use if publishing a preview; keep native resolution (`>= 1280×720`), `>= 4 fps`, and `>= 128` palette colors, bounding size with an explicit speed-up (`setpts=PTS/8`) rather than downscaling to a tiny preview. Verify dimensions/fps/duration/size and state that GIF is silent.
7. Update README/docs with exact embed/open/regeneration instructions only for observed outputs; embed the preview with portable Markdown image syntax and validate local image sources in the Markdown checker. Mark any un-rerun path NOT VERIFIED. Do not commit huge media unless explicitly requested.
```
