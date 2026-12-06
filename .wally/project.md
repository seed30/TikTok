# Project Profile

- Extension: generic
- Extension version: 2.0
- Workflow: 6 steps
- Language/runtime/framework version: follow actual project rules, never assume latest
- Project rules: .wally/stages/03-implement, .wally/.cursor/rules, .wally/.windsurf/rules, .wally/.agent/rules, .wally/.github/copilot-instructions.md, AGENTS.md
- Technical docs: .wally/docs/overview/system-architecture.md, .wally/docs/integrations/index.md, .wally/docs/apis/, .wally/docs/sqls/, .wally/docs/unittest/, .wally/docs/integration_test/, .wally/docs/devops/
- Branching and default baseline: follow project Git conventions

## Quality Gates

UT, incremental coverage, lint/format, and IT commands: fill from actual repo config and CI; never invent.
Default incremental line/branch thresholds: standard business 80%/70%, core logic 90%/80%, high-risk infra 90%/85%; glue/adapter/simple CRUD 70%–80% line with documented branch rationale. Exclude generated/declarative code with evidence; mark `N/A` if no executable branches. Stricter project rules remain in effect.

## Execution Adaptation

- Clarify / Plan: follow `.wally/stages/01-clarify/` and `.wally/stages/02-plan/`.
- Implement: follow default rules, project standard, and custom rules under `.wally/stages/03-implement/`.
- Build: configured under `.wally/config.json` -> `build` (`command` or `guide`); auto-skips when both are empty, otherwise executes with verification and rollback.
- IT: configured under `.wally/config.json` -> `it` (`command` or `guide` and `success_criteria`); auto-skips when both are empty, otherwise blocks honestly on missing tools/env or failure.
- Review & Commit: follow `.wally/stages/06-commit/` (commit rules: Existing project commit rules (supply the path)); Commit and Push require separate user authorization.
- External trackers / resource cleanup / cloud delegation: only when configured.
- Token: codex, cursor, codebuddy, claude; disabled is not zero usage.

## Project Customizations

Add project commands, gate sources, and special constraints here; preserved across init/upgrades.
If required execution details are incomplete, set `readiness: pending` and `gaps` in `.wally/config.json` (phase is `BLOCKED`, never auto-skipped).

<!-- wally:standards:start -->
## Stage Standard Entrypoints

Per-stage project standards live inside each stage folder (empty placeholders are skipped to save tokens; users may drop extra `*.md` rules or `skills/` directly into any stage folder):

- clarify: `.wally/stages/01-clarify/standard.md`
- plan: `.wally/stages/02-plan/standard.md`
- implement: `.wally/stages/03-implement/standard.md`
- build: `.wally/stages/04-build/standard.md`
- it: `.wally/stages/05-it/standard.md`
- commit: `.wally/stages/06-commit/standard.md`
<!-- wally:standards:end -->
