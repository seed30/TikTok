# 06 Commit · Final Review & Commit Rules

## Core Responsibilities

- Run `./skills/final-review/SKILL.md` (or user replacement) for final SOP compliance and code verification, recording findings in `06-review-commit.md`.
- Complete commit prep (Token report + commit message), then run `git add`, `git commit`, and `git push` only under explicit user authorization.

## Quality Gates

1. **Time-Log Hard Gate (P0)**:
   - `00-overview.md` must have exactly six rows (01–06); completed stages need second-precision start/end, duration, and turns matching Progress and actual artifacts.
   - Missing timestamps may only be backfilled from verifiable conversation evidence; otherwise redo the missing phase and record live timestamps.
   - Legitimate skips need complete rows (`start=end`, `0s`, `0` turns) and reasons.
2. **Docs Final Verification**: verify `.wally/docs/` accuracy, code anchors, and index consistency against the full final diff (committed, staged, unstaged, untracked).
3. **Token Report**: run the enabled client's `token_report.py`, write the summary into `00-overview.md`, and commit the task's `token.json` (never `token.json.tmp.*`); record disabled honestly without fabricating zero usage.
4. **Commit & Authorization**:
   - Delete `.wally/plans/design.md` before `git add` / `git commit` if present.
   - Default commit format: `<type>(<scope>): <subject>` (`feat/fix/perf/refactor/docs/test/chore`).
   - Stage only task-relevant files (including the task's `token.json`); never commit secrets, `token.json.tmp.*`, or temporary test artifacts; mark only "ready to commit" until Git commands actually succeed.

## Custom Extensions

- Put project-level review/commit standards in `./standard.md`, extra rules in `./*.md`, and custom or replacement skills in `./skills/`.
