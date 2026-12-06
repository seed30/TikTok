---
name: incremental-review
description: Dedicated 03 Implement incremental code review skill. Focuses on diff correctness, security, boundaries, concurrency/idempotency, compatibility, unit tests, and incremental coverage before entering 04 Build.
---

# 03 Implement · Incremental Code Review

Dedicated to `03 Implement` self-review (excluding 06 Commit time-log and Git checks) to catch defects before `04 Build`.

## Scope

- Full task code diff since baseline (committed, staged, unstaged, untracked source files) checked against `02-plan.md` and `./standard.md` / custom rules.

## Checklist

1. **Security (P0/P1)**: parameterized SQL, no hardcoded secrets/tokens/internal domains, input validation, context-appropriate escaping, standard crypto.
2. **Correctness & Boundaries (P0/P1)**: empty/single/overflow/negative bounds, concurrency protection, transaction/rollback, idempotency/retry/timeout, failure side effects attached only to terminal exits.
3. **Testability & Maintainability (P2/P3)**: UT covers Red → Green → Refactor, incremental line/branch coverage meets thresholds, clear contracts, no 3x duplicated logic, no unrelated edits.
4. **Compatibility & Docs (P1/P2)**: backward-compatible protocols/configs/migrations, affected `.wally/docs/` updated.

## Output

- Verify each finding against actual diff/call chain; filter style-only nitpicks.
- Record `P0–P3` findings in `03-implement.md`. All `P0`/`P1` findings must be fixed and re-tested before leaving `03 Implement`.
