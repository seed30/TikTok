# 04 Build · Build & Verification Environment Deploy Rules

## Pre-Check

- Build artifacts and deploy to the verification environment for `05 IT` (not production release).
- Read `execution.json` → `build`:
  - If `readiness == "pending"`: mark `BLOCKED` and ask the user to supply `gaps`; never auto-skip.
  - If both `command` and `guide` are empty: auto-`SKIPPED` (keep task-creation zero-duration row); skipped is not passed and must be disclosed in Review.
  - Otherwise: run `python3 .wally/scripts/sop_context.py --checkpoint build` and execute the configured method. Missing tools, environment, permissions, or failures stay `BLOCKED` until the user explicitly allows a skip; do not relabel that as unconfigured.
  - After an explicit user skip (for example "skip these two steps"), rewrite `BLOCKED` to `[SKIPPED: user authorized; not verified]`, check Progress, and record the authorization plus unverified scope. That is not a pass. Without that authorization, keep `BLOCKED`.

## Quality Gates

- Record deploy scope, code version, effective verification evidence, and executable rollback.
- For configured bug/performance tasks, capture pre-fix baseline A before updating (or document comparable historical evidence and rationale).

## Knowledge Base

- Read deployment guides bound in `.wally/project.md` and write back any new environment/deployment facts.

## Custom Extensions

- Put optional stage config in `./config.json` (takes precedence over root `.wally/config.json`); when `config.json` is not configured, fallback automatically reads non-empty `./standard.md`. Put extra rules in `./*.md`, and optional stage skills in `./skills/` (`wally-open-cli` remains available in `.agents/skills/`).
