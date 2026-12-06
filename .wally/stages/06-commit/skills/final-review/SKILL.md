---
name: final-review
description: Dedicated 06 Commit final review skill. Audits SOP compliance (time-log hard gate, Progress vs artifacts), final diff vs Plan alignment, gate evidence, and Docs consistency before commit.
---

# 06 Commit · Final Review

Dedicated to `06 Commit` delivery verification, focusing on end-to-end SOP compliance, Build/IT changes, and Docs accuracy.

## Gate 1: SOP Compliance (P0 — Blocks Commit on Failure)

1. Verify `00-overview.md`: accurate Meta fields, exact 01–06 time-log rows with second-precision start/end, duration, and turns matching Progress and artifacts, and valid skip rows (`start=end`, `0s`, `0` turns).
2. Verify gate evidence across `03-implement.md`, `04-build.md`, and `05-it.md` matches the final code state, with all skips and unverified boundaries disclosed.

## Gate 2: Final Diff & Knowledge Base

1. Compare the full diff against `02-plan.md`, checking Build/IT fixes for regressions, stray debug code, temporary files, or secrets.
2. Verify `.wally/docs/` pages, code anchors, and index reflect final behavior.
3. Check `.wally/plans/design.md` (delete before `git add`/`git commit` if present) and enabled Token reports.

## Output (`06-review-commit.md`)

- **SOP Compliance**: `Pass / Gaps / Gate Violation`.
- **Findings**: `P0–P3`, category (Code / SOP / Verification / Docs), location, impact, fix.
- **Merge Recommendation**: `Mergeable / Conditional / Do Not Merge / Insufficient Evidence`.
