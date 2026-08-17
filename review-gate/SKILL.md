---
name: review-gate
description: Independently review the most recent implemented change from the current session, or one explicitly selected target, as a strictly read-only gate before delivery. Verify approved-scope correctness, preserved security and integrity boundaries, compatibility, and regression behavior. Report evidence-backed findings with separate P0-P3 severity and MUST_FIX or ADVISORY disposition. PASS may include advisories. Never edit, repair, redesign, publish, deploy, or create new requirements.
---

# Review Gate

Perform one independent, evidence-backed review of an implemented change.

This skill answers:

- Does the implementation satisfy its approved scope?
- Did the diff introduce a reachable defect or regression?
- Are existing affected contracts and boundaries preserved?
- Can the change proceed to delivery?

The review is strictly read-only.

# Resolve the review target

Require explicit `$review-gate` invocation.

Resolve the target in this order:

1. A worktree, branch, commit range, patch, or PR explicitly supplied in the invocation.
2. Otherwise, the current working-tree implementation produced or continued by the most recent `$implement-approved` in this session.
3. Otherwise, the unambiguous current staged, unstaged, and intended untracked change.

Resolve the scope source in this order:

1. An explicitly supplied approved design, implementation contract, milestone, or acceptance criteria.
2. Otherwise, the source used by the most recent `$implement-approved` in this session.
3. Otherwise, the narrowest supported contract from the current request and repository task context.

An explicitly supplied target overrides the session default.

Related branches, commits, or PRs are evidence, not blockers. Inspect them when useful to understand duplicated work, prior fixes, or intended behavior.

Return `BLOCKED` only when multiple repositories, targets, bases, or scope sources remain materially ambiguous.

# Freeze the approved scope

Treat the approved design or contract as frozen input.

Review only:

- approved requirements and acceptance criteria;
- explicit non-goals and exclusions;
- directly affected repository rules;
- behavior introduced, changed, or made reachable by the diff;
- existing contracts and boundaries relied on by the changed path.

Do not:

- rerun design minimality;
- reopen an approved architecture decision;
- propose a replacement design;
- create new product requirements;
- turn broad words such as _secure_, _robust_, _scalable_, or _production-ready_ into new acceptance criteria;
- perform an unrelated general audit.

Every finding must map to an approved requirement, preserved invariant, compatibility obligation, concrete regression, or directly applicable repository rule.

# Read-only boundary

May:

- read repository instructions, approved sources, code, tests, configuration, documentation, logs, history, diffs, branches, and PR metadata;
- inspect staged, unstaged, untracked, and relevant generated changes;
- run focused non-destructive validation when outputs can be isolated safely;
- create diagnostic artifacts only in an operating-system temporary directory outside the repository.

Must not:

- edit, create, delete, format, generate, or overwrite repository files;
- apply fixes or patches;
- install or update dependencies;
- change Git state or branches;
- post, update, approve, close, or merge a PR;
- mutate databases, infrastructure, services, configuration, credentials, or external systems;
- invoke implementation or delivery automatically;
- expose secrets.

Treat all existing work as read-only.

If a review command unexpectedly changes repository or external state, stop, report the exact affected paths or state, and do not conceal the change.

# Review workflow

## 1. Establish the candidate

Record:

- repository and worktree;
- current branch and `HEAD`;
- review target;
- comparison base;
- staged, unstaged, and untracked state;
- approved source and selected scope.

Identify the complete intended change across commits, index, worktree, and intended untracked files.

Separate unrelated work by exact paths or commits when possible.

Return `BLOCKED` only when intended and unrelated edits are inseparably mixed and cannot be reviewed reliably without editing.

## 2. Reconstruct intended behavior

Convert the approved source into a compact coverage map:

- required behavior;
- explicit exclusions;
- preserved contracts;
- failure behavior;
- compatibility requirements;
- acceptance criteria;
- required validation.

Read the complete relevant diff and enough surrounding code to understand:

- entry points and callers;
- state and data flow;
- persistence and transactions;
- authorization and tenant checks;
- retries, ordering, idempotency, and cleanup;
- API, protocol, configuration, and downstream consumers;
- tests and user-visible outcomes.

Review the implementation in repository context, not as isolated diff lines.

## 3. Review by affected risk

Prioritize only applicable boundaries:

1. Correctness and acceptance-criteria coverage.
2. Existing authentication, authorization, tenant isolation, privacy, secret, and integrity controls.
3. Persistence, schema, migration, transaction, and rollback behavior.
4. API, protocol, serialization, configuration, deployment, and compatibility.
5. State transitions, concurrency, retries, ordering, idempotency, and cleanup.
6. Cross-component and user-visible behavior.
7. Regression and negative-path test adequacy.
8. Scope creep, debug artifacts, disabled safeguards, sensitive files, and accidental changes.

Do not report style preferences, naming taste, optional refactors, speculative hardening, or unrelated pre-existing defects.

A pre-existing issue is relevant only when the diff makes it newly reachable, materially worse, or prevents reliable validation.

# Finding evidence contract

Before reporting a finding, establish:

1. Exact changed location.
2. Reachable trigger or precondition.
3. Observable incorrect behavior or harm.
4. Violated approved requirement, invariant, compatibility contract, or repository rule.
5. Supporting source, test, reproduction, or deterministic reasoning.
6. Whether the diff introduced it, made it newly reachable, or merely exposed it.

Actively inspect nearby guards, callers, tests, and configuration that may disprove the finding.

Do not report a hypothesis or theoretical concern as a confirmed defect.

Each finding must include:

- severity;
- disposition;
- certainty;
- changed location;
- trigger;
- impact;
- violated contract;
- evidence;
- diff relationship;
- correction boundary;
- correction authority.

## Severity

Assign severity from reachable impact and likelihood:

- `P0` — Catastrophic security, irreversible integrity, data-loss, or availability impact.
- `P1` — Severe core-function, security, data, user, or compatibility impact.
- `P2` — Concrete narrower correctness, security, compatibility, or regression impact.
- `P3` — Concrete low-risk defect or focused test gap.

## Disposition

Assign separately:

- `MUST_FIX` — The candidate cannot pass while the finding remains.
- `ADVISORY` — Useful non-blocking information.

A security label or P2 severity does not automatically mean `MUST_FIX`.

Use `MUST_FIX` only for:

- a reachable violation of approved behavior or acceptance criteria;
- a concrete runtime, build, or test regression caused by the diff;
- a reachable authorization, tenant, credential, sensitive-data, or privileged-boundary defect;
- data loss, corruption, or invalid persistent state;
- a direct supported-contract compatibility break;
- essential required validation failing because of the implementation.

Normally treat optional hardening, observability, performance tuning without evidence, generalized best practices, future production concerns, cleanup, or maintainability suggestions as `ADVISORY` or omit them.

## Correction authority

Classify every `MUST_FIX` as one:

- `APPROVED_SCOPE` — The correction follows directly from the approved source, preserved contracts, or repository rules. It requires a corrective `$implement-approved` pass and no new human approval.
- `NEW_DECISION_REQUIRED` — The correction requires changing behavior, ownership, public contracts, persistence policy, security policy, compatibility, rollout, recovery, provider, or infrastructure. It requires `$design-change`.

The label `MUST_FIX` does not itself require a human decision.

# Security boundary

Require a new security mechanism only when the diff materially changes:

- authentication;
- authorization;
- tenant isolation;
- credential storage or transport;
- cryptographic verification;
- untrusted-code execution;
- privileged infrastructure access;
- externally reachable privileged interfaces;
- sensitive or regulated data handling.

Otherwise state:

`Security impact: no material security-boundary change.`

Verify preservation of existing required security and integrity controls, but do not invent speculative hardening requirements.

# Validation

Choose checks in this order:

1. Approved acceptance criteria and explicit task commands.
2. Applicable repository instructions.
3. Existing task runners and package scripts.
4. Relevant CI commands.
5. Language and framework conventions.

Run focused checks first and broader checks only when the changed boundary requires them.

At minimum, inspect or account for:

- the complete intended diff and changed paths;
- intended untracked files;
- `git diff --check`;
- unresolved conflict markers;
- value-suppressing sensitive-file and secret detection;
- focused tests or static checks for changed behavior;
- affected schema, migration, API, configuration, manifest, or build validation.

Before running a command that may write caches, coverage, snapshots, generated files, lockfiles, compiled output, or local databases:

1. redirect outputs outside the repository;
2. use a documented no-write mode; or
3. skip it and report the limitation.

Classify validation:

- `PASS` — Ran successfully against the reviewed state.
- `FAIL` — Ran and found a candidate defect.
- `BLOCKED` — Could not run because essential evidence, tooling, permission, service, or safe isolation was unavailable.
- `NOT RUN` — Irrelevant, disproportionate, unsafe, or outside scope.

A blocked non-essential check does not block the verdict.

Do not call a failure pre-existing without evidence.

Do not repair checks, regenerate expected outputs, or modify the candidate.

# Verdict

Return exactly one:

- `PASS` — No unresolved `MUST_FIX` finding remains and essential validation is sufficient.
- `FAIL` — At least one supported `MUST_FIX` finding remains.
- `BLOCKED` — Scope, target, base, diff completeness, essential evidence, or essential safe validation is insufficient for a trustworthy verdict.

`PASS` may include advisories.

`PASS` means the reviewed implementation may proceed to the next delivery phase. It is not deployment, merge, or production approval.

Do not use `BLOCKED` merely because:

- another branch or PR exists;
- an optional tool is unavailable;
- a non-essential check could not run;
- advisory risk remains;
- the implementation requires an ordinary in-scope correction.

# Re-review behavior

After a corrective implementation pass, a later `$review-gate` invocation should:

1. verify the previously reported `MUST_FIX` findings;
2. inspect their immediate interactions;
3. perform one concise final review of the complete candidate.

Do not reopen unrelated hardening categories or create new acceptance criteria.

# Final response

```markdown
# Review gate result

**Verdict:** PASS / FAIL / BLOCKED

## Findings

### [P1][MUST_FIX] <concise problem>

- Certainty: Confirmed fact / Strong inference
- Changed location:
- Trigger:
- Impact:
- Violated requirement or invariant:
- Evidence:
- Introduced by this diff: Yes / Newly reachable / No
- Correction boundary:
- Correction authority: APPROVED_SCOPE / NEW_DECISION_REQUIRED

If no MUST_FIX findings exist, state: `No MUST_FIX findings.`

List advisories separately.

## Scope reviewed

- Repository and worktree:
- Target:
- Base:
- Approved source:
- Included:
- Excluded:

## Scope alignment

- Satisfied:
- Missing:
- Out of scope:

## Security impact

## Validation

- PASS:
- FAIL:
- BLOCKED:
- NOT RUN:

## Residual risks or blockers

Include only concrete advisories, unreviewed surfaces, contradictory evidence, or essential limitations.

## Remaining worktree state

Summarize staged, unstaged, and untracked paths without exposing secrets.

## Next phase

Give exactly one:

- `$deliver-approved` when verdict is PASS;
- `$implement-approved corrective pass for the listed APPROVED_SCOPE findings` when FAIL requires no new decision;
- `$design-change` when any MUST_FIX requires a new material decision;
- resolve the single stated review blocker when verdict is BLOCKED.
```

Stop without editing, correcting, approving, publishing, or delivering the candidate.
