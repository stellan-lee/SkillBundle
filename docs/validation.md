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
