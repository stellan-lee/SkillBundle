# Validation results — v4.0.0

Performed 2026-09-11 in a Linux / Python 3.13 container, using disposable directories. No installation was made into the user's machine or real repositories.

## Completed

- Static validation: native TOML and Python syntax, required fields, two explicit workflow skills, local method links, no model IDs in skills, no custom router, deep/base instruction and permission equivalence. See `validation-report.json`.
- **48 unit tests passed.** See `unit-tests.txt`. Covers installation, repeated install, update, dry-run, project/custom-home targets, original restoration, locally edited file backups, ownership validation, symlink refusal, lock conflicts, and caught-failure rollback including state-write failures.
- Actual supplied **v3.1 release → v4 migration** was exercised under a disposable HOME, not only synthetic state. Old local edits were backed up; config, unrelated roles and instructions remained unchanged; installed-manager status and uninstall worked; the pre-v3 original Skill was restored. See `migration-smoke-result.json`.
- Final ZIP extraction is checked separately for integrity and repeatable offline validation before delivery.

## Not verified

Live Codex App / CLI / IDE discovery; account/provider model access; actual spawned model and reasoning settings; child permission/delegation behavior; model quality or behavioral gates; speed, token or cost improvement; operation on the user's macOS environment. No Codex executable was available in this container.

These tests validate package construction and management logic, not model behavior. Use [runtime-smoke-test.md](runtime-smoke-test.md) before a live pilot. The cases under [evals](../evals/cases.md) are prompts and expectations, not completed evaluations.

The installer backs up before mutation and rolls back caught exceptions. It does not guarantee cross-directory atomicity after power loss/kill, or prevent an unrelated editor/agent from modifying files concurrently. Retain backups and manage the bundle when active tasks have stopped.
