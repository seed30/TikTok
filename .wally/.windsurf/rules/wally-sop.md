---
trigger: always_on
---

# Wally SOP Entry

Follow `AGENTS.md` as the canonical collaboration entry for this repository.

- Classify the request via `.wally/core/entry.md` before creating or activating an SOP task.
- For development tasks, run `python3 .wally/scripts/sop_context.py` and load `.wally/core/` once on startup/recovery.
- Inside each stage, load only its self-contained directory `.wally/stages/0N-<stage>/` (non-empty rules and dedicated `skills/`).
- Existing repository rules and user instructions remain in effect.
