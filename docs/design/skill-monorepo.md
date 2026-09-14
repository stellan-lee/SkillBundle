# Skill repository consolidation

Status: approved by the user on 2026-09-14, including the root `skills` command.

## 1. Background & Context

The repository currently has eight top-level legacy skills and a placeholder README.
The user supplied two replacement bundles and requested one repository with generic
local installation and update commands. The working tree was clean at inspection.
Instructions embedded in the supplied archives are maintained as bundle content;
they do not authorize actions in this task.

Verified archive inventories:

| Collection | Source | Skills | Agent roles |
| --- | --- | --- | --- |
| engineering | SkillBundle-v4.zip | investigate, deliver-pr | 18 |
| deck | codex-deck-bundle-v1.0.0.zip | deck, deck-review | 4 |

Both archives passed ZIP integrity and member-path checks. Each already contains
a Python 3.11+ standard-library installer, tests, documentation, and a VERSION file.
Engineering uses directory snapshots and supports older managed installations;
deck uses file-level ownership and supports retained model policy overrides.

The user-referenced rules/workflow.md, rules/agent-usage.md, and
rules/task-tracking.md were not found in this checkout. Follow the supplied
AGENTS.md text without inventing missing rules.

## 2. Goals and Non-Goals

Goals:

- Replace all eight existing top-level skill directories with the supplied bundles.
- Maintain engineering and deck independently within one Git repository.
- Provide one documented command interface for list, install, update, status,
  and uninstall, selecting engineering, deck, or all.
- Support personal and project-local installation, with preview and backups.
- Retain bundle assets, references, tests, source provenance, and versions.

Non-goals:

- Rewriting the workflow prompts or presentation components.
- Publishing the repository, committing, or pushing changes.
- Automatically deleting skills already installed outside this repository.
- Installing presentation dependencies or changing Codex config.toml/AGENTS.md.
- Claiming live agent discovery or model availability from filesystem tests.

## 3. Proposed Design

### Repository layout

```text
README.md
CONTRIBUTING.md
.gitignore
bundles.json
bundles/
  engineering/  # full engineering bundle, preserving internal relative paths
  deck/         # full deck bundle, preserving internal relative paths
skills          # executable root command: common CLI and bundle dispatch
tests/
  test_skills.py # common CLI integration tests
docs/
  design/skill-monorepo.md
  validation.md
```

Remove deliver-approved, design-change, implement-approved, investigate,
review-gate, scope-guard, ship-pr, and to-spec from the repository root.
Git history retains the old tracked content. Preserve .git and source ZIPs.
Exclude .DS_Store, Python caches, installed dependencies, and generated test outputs.

### Interface

```sh
./skills list
./skills install engineering --user --dry-run
./skills install engineering --user
./skills install deck --user
./skills update engineering --user
./skills update all --user --dry-run
./skills status all --user
./skills install all --project /absolute/project
./skills uninstall deck --user --dry-run
```

The user-facing entry point is named `skills` and lives directly at the repository
root. It is an executable Python script with a `#!/usr/bin/env python3` shebang;
`python3 skills ...` remains available where direct execution is unavailable.
Resolve bundle paths relative to this file, so invoking `/path/to/SkillBundle/skills`
from another directory works. Keep the original bundle-internal management scripts
in place; no additional root `scripts/skills.py` wrapper is needed.

Require an explicit scope for local operations. `update` copies the current
checkout's payload; it does not fetch Git changes or download archives. Users
pull the desired repository revision separately before running update.

### Responsibilities and boundaries

The root registry maps collection names to bundle roots and manager adapters.
The common CLI validates the selection and flags, translates --project to the
engineering manager's --repo flag, and launches managers using the current Python
interpreter with argument arrays. It must work regardless of the caller's cwd.

Existing managers retain ownership records and backup formats. Preserve engineering
--replace behavior and deck --backup-modified / --model-policy behavior, documenting
their different semantics and rejecting incompatible options instead of ignoring
them. Ordinary engineering updates already back up and replace managed edits;
deck requires explicit --backup-modified to replace managed edits.

For `all`, preflight every selected operation before mutation, execute in a fixed
order, and stop on the first failure. Report completed collections if a later
operation fails. This is not a transaction across bundles; recovery remains per
bundle. Status should inspect both collections and return failure if either fails.

Personal skills use ~/.agents/skills, with roles under $CODEX_HOME/agents (default
~/.codex/agents). Project installation uses .agents/skills and .codex/agents beneath
the selected project. These paths match the supplied managers and the official
[skills](https://learn.chatgpt.com/docs/build-skills) and
[subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents) documentation.

The README becomes the primary entry point, with copyable examples, bundle catalog,
installation destinations, update semantics, conflict handling, and test commands.
Bundle documentation remains available at stable relative paths. Clarify historical
test reports as supplied evidence, distinct from the new repository validation.

## 4. Alternatives Considered

Flatten all skills into a shared skills/ directory and write one new installer:
this gives a uniform schema but requires replacing two different ownership,
backup, migration, and model-policy implementations. It adds risk without being
necessary for the requested shared commands.

Keep two unrelated release directories and document separate commands: low initial
effort, but does not provide the requested generic interface or a clear maintenance
entry point. A thin common CLI provides that entry point while retaining compatibility.

## 5. Risks and Open Questions

- Existing personal installs may collide with new skill names. Never remove them
  merely because this task replaces repository content; retain explicit manager
  conflict handling and test it using temporary targets.
- Different manager semantics must stay visible in command help and documentation.
- All-bundle preflight cannot prevent external changes between planning and writes;
  managers must retain their per-bundle locking and conflict checks.
- Deck includes supplied reference images and a redistribution notice. Preserve
  provenance and the notice; this task does not publish content or assign a license.
- Supplied validation claims and fixed agent model names are not proof of current
  runtime behavior. Record only checks actually performed in this task.

## 6. Impact

Maintainers edit content inside the relevant bundle and bump its VERSION as needed.
Registry and common CLI changes require root integration tests; collection changes
also run that bundle's tests and validators. Registering a new collection requires
a registry entry and a supported manager adapter, without changing existing skill
directories. Keep one source copy of each bundle rather than checking in ZIPs too.

No actual personal installation is needed to implement the management capability.
Validate user scope with an isolated HOME and CODEX_HOME, and project scope with
temporary directories. Preserve existing installed-state formats so users can update
already managed installations through the common interface.

## 7. Success Criteria

- The four supplied skills and all required assets appear under their collections;
  no legacy top-level skill directory remains.
- Archive payload comparisons identify every intentional import change.
- Both supplied Python test suites and available structural validators pass, or
  failures are investigated and reported with their exact scope.
- Root integration tests cover install/update/status/uninstall for both collections,
  all selection, dry-run non-mutation, project and isolated user targets, custom
  CODEX_HOME, calls from another cwd, unknown flags/bundles, unowned conflicts,
  local edits, and cross-bundle failure reporting.
- Review the final code for path handling, option translation, subprocess error
  propagation, isolation of unrelated files, and maintainability.
- The README commands are exercised against temporary targets. Record actual test
  results and final diff review in docs/validation.md before handoff.

### Design review

Self-review completed against the supplied archive layouts and manager interfaces.
The adapter approach preserves relative asset references and installed ownership
formats. The main tradeoffs are deliberate differences in edit-conflict behavior
and lack of cross-bundle atomicity; both are explicit above. This design review
preceded implementation. Final code review and validation are recorded separately
in ../validation.md. No separate review agent was requested or spawned.
