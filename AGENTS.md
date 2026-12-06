# TikTok — AI collaboration entry

Classify the request using `.wally/core/entry.md` first. Consultation and lightweight documentation do not create SOP tasks. For development, locate the branch task and load `.wally/stages/0N-<stage>/` for the active phase. Create new tasks through `.wally/scripts/create_task.py` using `.wally/templates/`.
Follow the technical documentation links in `.wally/docs/INDEX.md` and `.wally/project.md`. Existing repository constraints remain in force.


<!-- wally-init:entry:start -->
## Classify the request first

- **Requires SOP**: feature implementation, bug fixes, refactoring, performance optimization, or changes that alter program behavior (APIs, config, scripts, agent rules/skills, and their accompanying plans/docs).
- **Handle directly (no SOP task)**: Q&A, explanations, read-only analysis/review, status checks, light prose-only doc edits, and staging/committing existing changes (existing task gates and authorizations still apply).
- Classification depends on the nature of the work, not phrasing or diff size; enter SOP if consultation turns into development edits.

## Development Task Startup Check

For development requests, before designing or editing business files:
1. Read `.wally/core/entry.md` and run `python3 .wally/scripts/sop_context.py` to route by active branch (if unbound, auto-cut a new branch when on `main`/`master`/`HEAD` or reuse the current non-default branch, run `create_task.py`, and enter `01 Clarify`).
2. Report actual branch, task directory, current stage, and next step in the first work update.
3. **Self-contained stage loading**: read `.wally/core/` once on startup/recovery; inside stage N, load only `.wally/stages/0N-<stage>/` (`README.md`, non-empty `standard.md`, custom `*.md`, and `skills/`). Re-route after compaction, branch switches, or subagent delegation.

## Six-stage cycle

- 01 Clarify: clarify requirements and record the current stage and the next step.
- 02 Plan: write the design and implementation plan, including the rationale.
- 03 Implement: implement the change, then update knowledge after verification.
- 04 Build: build the artifacts and prepare deployment.
- 05 IT: run integration tests and verification before review.
- 06 Commit: review the evidence, then commit and report the current stage and next step.
- Knowledge writeback: update knowledge pages affected by this change in `.wally/docs/INDEX.md`.
- Stage tailoring: skip Build or IT only when both command and guide are empty and readiness is not pending, because a skip is not a pass; never treat it as verified, and record the reason in Review.
- Context recovery: after compaction, a branch switch, or handoff, resume from the current stage by reading `.wally/core/entry.md` again.

### Stage Dependency Quick Reference

> Read `.wally/core/` once on startup/recovery; upon entering any stage, load only its self-contained directory (`.wally/stages/0N-xxx/` non-empty rules and dedicated `skills/`) and run its checkpoint.

| Stage | Stage Directory (Default Rules + Project Standard + Dedicated Skills) | Tools / Checkpoints |
|---|---|---|
| 01 Clarify | `.wally/stages/01-clarify/` | `sop_context.py`, `create_task.py`, `date` |
| 02 Plan | `.wally/stages/02-plan/` | `.wally/docs/INDEX.md`, `date` |
| 03 Implement | `.wally/stages/03-implement/` | `sop_context.py --checkpoint implement`, UT/coverage |
| 04 Build | `.wally/stages/04-build/` | `sop_context.py --checkpoint build`, `config.json` (optional `wally-open-cli`) |
| 05 IT | `.wally/stages/05-it/` | `sop_context.py --checkpoint it`, `config.json` (optional `wally-open-cli`) |
| 06 Commit | `.wally/stages/06-commit/` | `token_report.py`, `git`, `date` |

- Before Implement / Build / IT, run the corresponding `--checkpoint` when `.wally/scripts/sop_context.py` exists in the repository. Only when it actually exits with code `3` should you await user confirmation: display the reason and the exact 12-hex token `CONFIRM SOP <12-hex>` printed by the script and wait for the user to send it (never self-confirm, edit `.wally/local/sop-confirmations.json`, or fabricate a token such as `CONFIRM SOP 3` when no script ran or exit code was not `3`).
- Build / IT auto-skip (`SKIPPED`) only when both `command` and `guide` are empty in `.wally/config.json` and `readiness != "pending"`. When the user explicitly allows skipping a configured but blocked Build / IT phase, record `[SKIPPED: user authorized; not verified]` instead of leaving it `BLOCKED` or relabeling it unconfigured. Skipped is not passed; disclose in Review.

## Client Directory Symlinks

Managed client configs live in `.wally/.{codex,cursor,codebuddy,claude,windsurf,github,agent}`. If the current client root dir is absent, create a relative symlink to `.wally/.<client>` (for Copilot, link only missing files) without overwriting existing user files. Hooks only guard recognized business edits; shell/git commands are not allowlisted, and existing client permissions and user authorizations remain in effect.
<!-- wally-init:entry:end -->
