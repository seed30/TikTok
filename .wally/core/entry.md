# SOP Task Routing and Scope

<!-- wally:sop-scope:start -->
## Classify the request first

- **Requires SOP**: feature implementation, bug fixes, refactoring, performance optimization, or changes that alter program behavior (APIs, config, scripts, agent rules/skills, and their accompanying plans/docs).
- **Handle directly (no SOP task)**: Q&A, explanations, read-only analysis/review, status checks, light prose-only doc edits, and staging/committing existing changes (existing task gates and authorizations still apply).
- Classification depends on the nature of the work, not phrasing or diff size; enter SOP if consultation turns into development edits.
<!-- wally:sop-scope:end -->

## Task Routing (Development Requests Only)

Run `python3 .wally/scripts/sop_context.py` from the repository root to match `.wally/plans/*/00-overview.md` by the active Git branch:

1. **Matched task**: load `00-overview.md`, global `.wally/core/workflow.md` (once at startup/recovery), `.wally/project.md`, and the active stage folder `.wally/stages/0N-<stage>/`.
2. **No matched task**: do not pause to ask for a branch name. If on `main`/`master`/`HEAD`, preserve uncommitted changes and run `git checkout -b <new-branch>` (default `feat/<short-slug>` or `fix/<short-slug>`); if already on a non-default branch, reuse it. Run `python3 .wally/scripts/create_task.py YYYY-MM-DD_title --branch <branch>` and enter `01 Clarify` immediately. If `.wally/plans/design.md` exists, initialization skips `01 Clarify` into `02 Plan` (delete `design.md` before committing in `06 Commit`).
3. **Errors**: resolve missing files or multiple branch matches before implementing.

## Loading Principle (Global Once + Self-Contained Stage)

- **Startup / recovery**: read `.wally/core/` (`entry.md` + `workflow.md`) once.
- **Per stage**: load only `.wally/stages/0N-<stage>/` (`README.md`, non-empty `standard.md`, user `*.md`, and `skills/` index). Do not load unrelated stages.
- Existing repository coding rules and user authorization boundaries remain in effect.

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
