# Investigate workflow visualization — change validation

Date: 2026-10-19. Scope: engineering 4.5.1; evidence-grounded, optional
Mermaid flowcharts for `$investigate` without new runtime tools or roles.

## Checks performed on the connected GitHub branch

- 12 focused content/invariant checks **passed**: frontmatter, skill line budget,
  self-contained reference link, read-only behavior-only result, explicit invocation,
  Mermaid example, 5–9/12 node guidance, evidence rules, distinct publication/runtime
  states, test addition, version alignment, and no model binding.
- GitHub base/head comparison showed 11 commits and only the scoped skill,
  evaluation/test, version and documentation changes.
- Python unit suites, structural validator and actual Codex skill invocation:
  **NOT RUN**. The working container cannot resolve github.com to check out the
  private repository; connector-based file reads/writes are not a local checkout.
  Do not infer behavioral validation from the focused checks above.

## Required follow-up validation

From a checkout of this branch, run
`PYTHONDONTWRITEBYTECODE=1 python3 bundles/engineering/scripts/validate.py`,
`PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s bundles/engineering/tests -v`
and `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v`.
Then pilot an explicit `$investigate` on (1) a multi-service execution flow,
(2) a diagnosis-only question and (3) a static config fact. Check that only the
first case needs the Mermaid diagram and no plan is invented for read-only questions.

The remaining sections record older release validation and must not be presented
as checks of engineering 4.5.1.

---

# Interactive and selective installation validation

Date: 2026-09-19. Scope: approved [interactive installation design](design/interactive-selective-installation.md),
engineering 4.3.0, deck 1.1.0, and create-deviceshifu 1.1.0.

## Final results

| Check | Result |
| --- | --- |
| Root CLI/catalog/selection/terminal suite | 35 tests passed |
| Engineering manager suite | 68 tests passed |
| Deck full helper and manager suite | 49 tests passed |
| Standalone deviceShifu manager suite | 16 tests passed |
| Engineering structural validator | 467 checks passed |
| Deck release checksums | All 76 recorded entries verified |
| Original deviceShifu payload | All 11 files remain byte-identical to the ZIP |
| Changed documentation links | 38 links verified |
| Final whitespace check | Passed |

**168 tests passed.** Root/engineering/standalone tests use standard-library Python.
The deck suite ran with `.venv/bin/python` and its declared helper dependencies;
these development dependencies are not installed by the skills command.

## Interaction and lifecycle evidence

The root suite exercises actual pseudo-terminals for curses and numbered frontends:
single skill installation, multiple cross-collection skills, agents-only selection,
bundle selection, search preserving hidden selections, Back, resizing, cancellation,
EOF/SIGINT, and terminal restoration. Preview-only mode displays its no-write intent
and leaves both the project and isolated home unchanged. Noninteractive requests
with no selected bundle or items refuse rather than silently installing everything.

A separate manual curses session selected investigate, deck-review, repo_mapper,
and deck_visual_reviewer using multiple search filters. The preview listed exactly
four items and absent companions. After confirmation, filesystem inspection found
only the two chosen skill directories and two chosen agent TOMLs in the temporary
project. Both managers recorded selected installation mode and item versions.

Manager tests cover incremental additions, full-bundle expansion without overwriting
managed edits, selected updates/removals, retained unselected ownership/originals,
mixed item versions, deck model-policy isolation, old-state compatibility, symlink
and conflict refusal, locking, backups, rollback, and final-item cleanup. The root
suite also preserves multi-collection preflight and partial-failure reporting.

## Independent review and corrections

An independent read-only reviewer examined all three managers, their tests, the root
entry point, catalog/selection/UI modules, registry, and companion metadata. Review
finished with approval and no unresolved actionable findings. Findings corrected
before the final checks were:

- Implicit updates of partial engineering installations now retire old deviceShifu
  ownership without reintroducing explicitly removed items.
- Retirement of the final runtime item removes active state and removes or restores
  management helpers through the existing transaction; original helpers and backups
  remain recoverable.
- Multi-bundle TUI option validation uses the exact selected collections, avoiding
  acceptance of flags applicable only to an unselected bundle.
- Missing owned deck agents report MISSING and appear in absent-companion notices.
- An empty explicit bundle selection is rejected instead of defaulting to all.

The reviewer independently reproduced the ownership transitions and option/companion
cases in temporary scopes. Terminal behavior was checked through the implementation,
tests, and the separate PTY executions above; the reviewer did not independently
rerun all suites. Initial command-line worker startup failed because the installed
CLI could not use its configured model; app-native workers completed the scoped work
without changing models or upgrading the user's CLI.

## Boundaries and provenance

All mutating installation tests and the manual session used isolated temporary
homes/projects. No personal skills or agents were installed, removed, or refreshed.
Live Codex discovery, model access, and skill workflow execution were not tested.
Companion notices report file availability, not runtime usability. Full-screen
terminal coverage was on macOS; the numbered fallback and explicit CLI remain
available where full-screen initialization is unavailable.

Existing imported skill payloads and native agent definitions remain unchanged.
The deck manager, release metadata, documentation, and checksum manifest changed;
new installer tests and companion metadata were added. Historical archive hashes
in imports.json are retained. Per-collection backups/rollback are not crash-atomic
and do not provide one transaction across collections. Avoid concurrent edits or
cross-collection operations against the same target.

Reports below describe earlier releases and their validation, not this candidate.

---

# Standalone create-deviceshifu validation

Date: 2026-09-19. Scope: independently installable create-deviceshifu 1.0.0 and
engineering 4.2.0 migration. Design: [standalone collection](design/create-deviceshifu-standalone.md).

- Root CLI suite: 21 tests passed.
- Engineering suite: 48 tests passed; structural validator: 465 checks passed.
- Standalone manager suite: 12 tests passed.
- Skill-creator quick validation and self-contained Markdown links passed.
- All 11 skill files remain byte-identical to the supplied ZIP at their new path,
  `bundles/create-deviceshifu/skills/create-deviceshifu/`.
- Changed documentation links and final whitespace checks passed.

**81 tests passed.** Fresh standalone installation contains just this skill and
no custom agents. Coverage includes project/user scopes, CODEX_HOME, direct and
root manager commands, non-mutating previews, updates from changed checkout files,
modified-file backup flags, unowned directories, symlink and ownership refusal,
installer locking, rollback on injected state-write failure, and uninstall.

Migration tests simulate engineering 4.1.0, verify that its ownership blocks the
standalone install, preserve edited content in engineering backups, retire the old
ownership, and install the standalone skill. Uninstalling engineering afterward
leaves the standalone skill intact. A separate case verifies engineering restores
an original pre-bundle skill and standalone installation refuses to overwrite it.
All-collection preflight also refuses a conflict in the third collection before
any collection writes.

Self-review covered the new manager, CLI adapter, engineering retired-slot handling,
regression cases, documentation, and archive fidelity. The retired slot permits
cleanup of old state but is excluded from new engineering payloads. The standalone
manager uses its own state, validates ownership and target paths, rejects symlinks,
backs up complete directories, and restores prior content on caught failures.
No independent agent review was used; no unresolved findings remain in this scope.
Initial integration runs exposed fixture assumptions about two collections and
links to the former skill location. Those were corrected before the passing runs.

All installs were temporary. Personal installations were not changed. Live device
behavior and Codex discovery were not tested. Deck sources were unchanged; the
root suite exercised coexistence but the deck helper suite was not rerun. Backups
and rollback are not crash-atomic, and cross-collection concurrent operations are
unsupported. The import record retains its original engineering provenance and
now records the current standalone location. Reports below are historical.

---

# create-deviceshifu import validation

Date: 2026-09-19. Scope: engineering 4.1.0 skill packaging and installer integration.
Design: [create-deviceshifu import](design/create-deviceshifu-import.md).

- Root CLI suite: 18 tests passed.
- Engineering suite: 48 tests passed.
- Engineering structural validator: 540 checks passed.
- Skill-creator `quick_validate.py`: passed.
- All 11 imported files match `create-deviceshifu.zip` byte-for-byte; archive SHA256
  recorded in [imports.json](imports.json). Existing imported skill files are unchanged.
- `./skills list` lists create-deviceshifu under engineering 4.1.0.
- Final diff and whitespace check completed.

The new regression constructs a previous two-skill release and verifies upgrade
preview makes no changes, an unowned same-name skill blocks the update without
mutation, a successful update installs the complete directory, and uninstall
removes it. The existing lifecycle test now also checks the added skill on fresh
installation and removal. One stale version assertion failed on the first run;
it was corrected to match the updated fixture, and all 18 root tests then passed.

Self-review covered manager registration and ownership, validator scoping, tests,
version/catalog consistency, documentation links, and archive fidelity. Dispatch
and removed-orchestration-runtime checks still apply to both existing workflows;
all three skills receive metadata and self-contained reference checks. No
independent reviewer was used and no unresolved findings remain in this scope.
The referenced AGENTS.md rules files were absent from this checkout and from the
parent AGENTS.md directory; the available instructions and CONTRIBUTING.md applied.

All installation tests used temporary scopes. Personal installations were not
modified. Live Codex discovery, device I/O, deployment, and the imported behavioral
evaluations were not run. Deck sources were unchanged; the root integration suite
covers collection coexistence, but the separate deck helper suite was not rerun.

The following consolidation report is historical evidence from 2026-09-14; its
archive-equality claims describe the repository before this import.

---

# Consolidation validation

Date: 2026-09-14. Environment: macOS, Python 3.14.6.
Scope: the approved repository restructuring and root `skills` command.

## Results

| Check | Result |
| --- | --- |
| Root CLI integration suite | 17 tests passed |
| Engineering suite | 48 tests passed |
| Deck suite | 39 tests passed |
| Engineering structural validator | 463 checks passed |
| Deck SHA256SUMS | All 75 entries verified |
| Archive payload comparison | All 126 files accounted for; one test-only modification |
| Legacy root skill removal | All eight directories removed |
| Root documentation links and whitespace | Checked before handoff |

**104 tests passed in total.** Commands are documented in
[CONTRIBUTING.md](../CONTRIBUTING.md). The root and engineering suites used system
Python; deck tests used `.venv/bin/python` with the supplied requirements installed.
The development environment is ignored by Git and is not part of installed skills.

Root integration coverage includes actual local install, update, status, and uninstall
for both collections, isolated user and project scopes, custom CODEX_HOME via flag
and environment, paths containing spaces, execution from another directory, and
content/version changes in a copied checkout. Dry-run snapshots cover unchanged
destination files and directories. Tests exercise unowned-file conflicts, engineering
original restoration, managed edits and backups, persistent deck model policy,
symlink rejection, invalid options, and malformed registry entries.

Compatibility tests install through the original managers and then update/uninstall
through the common command. All-collection tests verify that a deck preflight
failure prevents engineering writes. Synthetic managers inject a failure after
successful preflight to verify partial-completion reporting. Status tests verify
that a failed manager does not prevent inspection of the next collection.

## Import provenance and intentional changes

[imports.json](imports.json) records the original archive hashes and file counts.
All 50 engineering files and 76 deck files were compared against their ZIP members.
There are no omitted or additional files inside either imported bundle.

The only byte difference is in
`bundles/engineering/tests/test_bundle.py`: the temporary-home fixture now resolves
its root path before constructing `home`. The original two dry-run tests failed on
macOS because `/var` is a symlink to `/private/var` and the snapshot helper rejects
symlinked paths. Production installation already resolves its anchor. The fixture
change aligns tests with that behavior without weakening symlink protection.

The deck suite initially lacked `jsonschema`; its schema test errored and its
positive quality-gate test returned draft. Running with the supplied dependencies
in an isolated virtual environment resolved both failures. No deck code changes
were needed.

Both shipped managers, all four workflow skill files, every custom agent definition,
and all deck assets remain byte-identical to the archives. Supplied historical
validation reports remain in their original locations and are separate from this
report's current results.

The pre-commit staged whitespace check reports one trailing space in the original
`bundles/deck/skills/deck/components/ui/app.js:22`. It is preserved to retain archive
and checksum fidelity. New repository files and the modified engineering fixture
pass the staged whitespace check.

## Code review

A self-review was performed after implementation; no independent review agent was
requested or used. Reviewed the root command, registry, integration tests, fixture
change, documentation, and the adapter boundaries against both supplied managers.

- Relative project, model-policy, and CODEX_HOME inputs resolve before launching
  managers from their bundle directories. Subprocess calls use argument lists.
- Collection-specific options are either routed to the correct adapter or rejected.
  Read-only status/list commands reject mutation-only options.
- The root command retains native manager state, locking, backup, and migration
  behavior instead of implementing a second ownership system.
- Mutations targeting both collections preflight before writes. Runtime failures
  return a nonzero exit status and identify already completed collections.
- Registry review found a malformed adapter could otherwise raise an uncaught
  type error. Added type validation and a regression case before the final suite run.
- The README documents engineering's whole-directory replacement policy, deck's
  explicit local-edit override, backup locations, and the limits of `all` operations.

No unresolved findings were identified within this review scope.

## Validation boundaries

All install tests used temporary directories and isolated personal environment
variables. The actual user's installed skills and Codex configuration were not
modified. This task does not establish live Codex skill/role discovery, account
model access, agent behavior, slide visual quality, or external rendering availability.
Optional JavaScript presentation components were preserved but not rerun because
they were unchanged. The supplied deck tests do exercise Python presentation helpers.

Operations remain transactional per bundle, not across the two collections and not
across machine crashes. A failure after one collection succeeds may require recovery
using that manager's reported backups. Existing legacy copies outside this repository
are not automatically uninstalled. Validation was completed before the user's
subsequent request to commit and push the changes to main.
