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
