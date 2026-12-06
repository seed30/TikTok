# 02 Plan · Design & Test Planning Rules

## Core Responsibilities

- Based on `01-clarify.md` (or `.wally/plans/design.md`) and actual source code, write `02-plan.md` (do not edit business source code yet).
- Define impacted modules, call chains/state machines, data & protocol compatibility, UT/IT plans, risk level, and rollback.

## Quality Gates

- Ground the plan in actual source code, existing tests, architecture/API docs, and upstream/downstream contracts.
- Inspect call chains, fallback/retry paths, multi-terminal exits, side-effect hooks (fire once at terminal state, never on intermediate failure), compatibility, and rollback.
- Design UT/IT first: positive, negative, boundary, recovery, idempotency for writes, external dependency failure, explicit UT mock boundaries, and Unicode cases for JSON/CJK data.
- For bug/performance tasks, define problem criteria, minimal repro layer, equivalence conditions, and metrics.

## Knowledge Base

- Read relevant architecture, API, SQL, and test docs; record read paths, source verification, and expected affected knowledge pages in `02-plan.md`.

## Custom Extensions

- Put project-level requirements in `./standard.md`, extra rules in `./*.md`, and optional stage skills in `./skills/<name>/SKILL.md`.
