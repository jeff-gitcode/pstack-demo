# 02 — Prerequisites

| Requirement | Verified local value | Notes |
|---|---|---|
| OS | Linux/WSL2 | Any local environment with Python/uv should work |
| Python | 3.14.4 | `pyproject.toml` requires `>=3.12`; `.python-version` pins `3.14` |
| uv | 0.11.7 | Used for lock, sync, and running commands |
| Git | Present | Used for local commits; no remote required |
| Network | Not needed after sync | Runtime and tests are offline |
| Model/cloud credentials | None | Not used and not permitted by scope |

Optional tools such as OCR or code-graph binaries are not required. Hosted CI cannot be verified locally.
