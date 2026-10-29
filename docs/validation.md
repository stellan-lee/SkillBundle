# Understand → Deliver workflow validation

Date: 2026-10-29. Candidate: engineering 4.6.0, based on main commit
`6021896cf77156bcc02c4bc7bb154a14fba176e9`.

## Scope and approach

Replace the mandatory design/approval workflow with a read-only Understand entry
gate and one Deliver pipeline. Preserve original delivery intent through Chat;
keep discussion-only requests read-only until explicit delivery intent is given.
The gate inspects relevant repository evidence and resolves Goal, Expected Behavior,
Scope and Acceptance Criteria before any task mutations. Material ambiguity stops
the whole delivery flow rather than allowing guessed defaults or parallel slices.

Update both engineering skills, shared references, metadata, bundled global
`AGENTS.md`, optional instructions, catalog/version and user documentation together.
Remove the obsolete investigation plan and pre-approval scope-review references.
Keep installer implementation, native roles/models, other collections, independent
implementation review and operational authorization safeguards unchanged.

## Executed checks

| Check | Result |
| --- | --- |
| New engineering instruction-contract suite | 16 tests passed |
| Global instruction/template and installer regression suite | 6 tests passed |
| Mirrored unchanged `skillbundle/user_agents.py` | Git blob identity matches baseline |

Commands run against the prepared candidate files with Python 3.11+:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s bundles/engineering/tests -p test_workflow_contract.py -v
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p test_workflow_instructions.py -v
```

The first suite checks instruction contracts: gate ordering, shared references,
intent preservation and cancellation, discussion-only behavior, repository evidence,
strict read-only boundaries, no approval-artifact dependency, stopping all mutations
on ambiguity, resume rules, metadata compatibility and preserved delivery safeguards.
These are static regression checks, not executed model-behavior evaluations.

The second suite uses the actual unchanged global-instruction installer in isolated
temporary Codex homes. It checks the new template contract, fresh installation,
backup of previous content, idempotence, non-mutating preflight and symlink refusal.
Its mirrored module's Git blob SHA matches baseline:
`1b172291b9660b5715ed1e04b63f2e4abc2d9a78`.
No personal Codex configuration or installed skills were changed.

## Not run and review limitations

The working environment contains connector-fetched candidate files, not a complete
checkout. Direct repository download was unavailable. Therefore the existing full
root suite, existing full engineering manager suite, whole-bundle structural
validator, full installation/update preview and other collection suites were
**NOT RUN**. The 22 passing tests must not be described as a full repository pass.

Live Codex skill discovery, model/agent access and the conversational behavior
cases were **NOT RUN**. They remain documented in the engineering runtime smoke
test and evaluation cases. In particular, static text checks cannot establish that
an agent always respects the no-write boundary or automatically resumes correctly.

The changes received author self-review for instruction consistency, scope and
reference integrity. No separate independent reviewer or live agent review was
available; do not interpret this report as an independent-review PASS. Publish as
a Draft PR with these limitations visible. Remote CI status is reported separately
from these local results and is not presumed green.

## Historical evidence

The previous validation report is preserved byte-for-byte in
[validation-history-2026-09-19.md](validation-history-2026-09-19.md). Its results
refer to earlier releases, not this candidate. Immutable import provenance and
historical collection reports are unchanged.
