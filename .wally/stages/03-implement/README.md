# 03 Implement · Coding & Self-Test Rules

## Pre-Check

- Run `python3 .wally/scripts/sop_context.py --checkpoint implement` before editing business code.
- Follow non-empty `./standard.md` and custom `./*.md` rules; when rules conflict, the stricter rule applies.

## Quality Gates

1. **Red → Green → Refactor**: write failing tests first (expected assertion failure, not syntax/env failure), implement to pass with the same assertions, keep passing after refactoring. Do not fabricate Red/Green for docs-only changes.
2. **Incremental Coverage**: verify incremental line/branch coverage on added/modified production code against `.wally/project.md` thresholds; mark `N/A` if no executable branches; never fabricate or substitute total repo coverage.
3. **Docs Writeback**: update affected authoritative `.wally/docs/` pages, code anchors, and index based on actual diff; record source→doc mapping and verification in `03-implement.md`.
4. **Incremental CR**: run `./skills/incremental-review/SKILL.md` (or user replacement) on the current diff; resolve all P0/P1 findings before entering `04 Build`.
5. **Evidence**: record exact commands, exit codes, key outputs, and conclusions in `03-implement.md`.

## Custom Extensions

- Put project-level coding/test standards in `./standard.md`, extra rules in `./*.md`, and custom or replacement skills in `./skills/`.
