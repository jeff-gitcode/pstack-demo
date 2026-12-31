# Runtime Probe — Pre-Implementation Environment Record

Observed before implementation on 2026-12-31:

| Probe | Command | Observed result |
|---|---|---|
| Python | `python3 --version` | `Python 3.14.4`; exit `0` |
| uv | `uv --version` | `uv 0.11.7 (x86_64-unknown-linux-gnu)`; exit `0` |
| Git baseline | `git rev-parse HEAD` after hygiene commit | `d8fe8d4...`; exit `0` |
| Source fetch (article) | mobile-UA `curl` to WeChat URL | HTTP 200, title `24 条原则、22 套流程 pstack 入门指南`; exit `0` |
| Upstream catalog | `git clone --depth 1 https://github.com/backnotprop/pstack.git` | commit `dc8edf6e5e0dcff3bfd5ab6e4390916df0ad0c44`; counts 24/22/60/2 |
| OCR tools | `command -v tesseract`, Python package checks | Not installed; article card OCR not executed (`NOT VERIFIED`) |

Application probe results are recorded in `docs/evidence.md` after implementation.
