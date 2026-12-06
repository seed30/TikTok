# Task cases

This directory is private to the current task. Other requirements must not read it or pass its files to a runner.

Observable behavior must be converted from `02-plan.md` during `05 IT` into executable case files (such as `browser_it.json`, `regression.json`, or `.feature` under this task's `cases/` or the project IT cases directory). This note alone is not a case. Copy cases that later requirements should run into `tests/integration_test/` (declarative IT/E2E cases) or `tests/regression/` (browser JSON under `tests/regression/browser/`, and other checks as `tests/regression/test_*.py`). Record `promoted:` or `retained:` in the IT note. Later requirements look at `tests/integration_test/` and `tests/regression/`, not at another task directory.

Keep run logs, credentials, and temporary reports out of the repository.
