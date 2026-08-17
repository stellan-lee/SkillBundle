---
name: deliver-approved
description: Deliver the most recent complete design or implementation contract from the current session, or one explicitly selected source, through implementation, validation, independent review, bounded correction, and creation or update of exactly one Draft pull request. The invocation itself approves the selected Draft or Proposal. Resolve in-scope implementation, review, Git, branch, PR, and CI problems autonomously. Stop only when continuing requires a new material decision, unsafe destruction of user work, or unavailable external authority. Never merge, deploy, release, force-push, or rewrite history.
---

# Deliver Approved

Advance one approved scope to one safe, reviewable Draft pull request.

Default flow:

```text
PRECHECK
→ IMPLEMENT
→ VALIDATE
→ REVIEW
→ CORRECT when required
→ FINAL REVIEW
→ SHIP
→ ONE DRAFT PR
```

The target is a reviewable Draft PR, not production perfection.

# Resolve and approve the source

Require explicit `$deliver-approved` invocation.

Resolve exactly one source in this order:

1. An exact design path or complete implementation contract supplied in the invocation.
2. Otherwise, the most recent complete design or implementation contract created or materially revised by `$design-change` in the current session.
3. Otherwise, one explicitly selected milestone from that source.

Examples:

```text
$deliver-approved
$deliver-approved backend milestone
$deliver-approved docs/designs/gateway-removal.md
```

`$deliver-approved` without a path means:

> Approve and deliver the most recent complete design or implementation contract from this session.

When the selected source is `Draft` or `Proposal`:

1. Treat this invocation as human approval of its current content.
2. Change only its authoritative status to `Approved`.
3. Continue directly into delivery.
4. Do not request approval again.
5. Do not rerun `scope-guard`.
6. Do not change substantive design content.

Do not require hashes, fingerprints, lifecycle markers, approval ledgers, timestamps, approver IDs, or guard metadata.

Return `BLOCKED` only when no complete source can be resolved or multiple sources remain equally plausible.

# Modes

Support:

- **Default:** Deliver the complete selected scope.
- **Milestone:** Deliver only one independently implementable milestone.
- **Continue:** Reconstruct repository, implementation, review, branch, PR, and CI state and resume from the earliest incomplete phase.
- **Strict review:** Require a genuinely separate reviewer context.
- **Same-context review:** Permit role-separated review in the current context and disclose it.
- **Correction limit:** Default `max-corrections=3`; accept values from 1 through 3.

When neither review mode is specified:

1. Prefer an isolated reviewer when genuinely available.
2. Otherwise use same-context read-only review.
3. Disclose the actual review mode.
4. Do not stop merely because isolated review is unavailable.

Only `strict-review` requires stopping when isolation is unavailable.

# Phase contracts

Use the installed contracts for:

- `implement-approved`;
- `review-gate`;
- `ship-pr`.

Use native skill composition when genuinely available.

Otherwise follow those contracts in the current context and report that the contracts were followed. Do not falsely claim that separate skills or agents were invoked.

The orchestrator owns:

- source resolution;
- phase sequencing;
- correction limits;
- state reconstruction;
- blocker routing;
- consolidated reporting.

The phase contracts own their implementation, review, and shipping boundaries.

# Core autonomy rule

Do not stop merely because a phase encounters a problem.

Resolve it autonomously when the action:

- follows directly from the approved source;
- preserves approved behavior and boundaries;
- does not expand scope;
- does not require a new material decision;
- does not destroy unrelated user work;
- is authorized in the current phase.

Autonomously handle:

- implementation defects;
- in-scope `MUST_FIX` findings;
- validation and CI failures caused by the change;
- missing approved tests, documentation, manifests, migrations, or configuration;
- harmless repository or file-layout drift;
- partial existing implementations;
- relevant existing branches, commits, or PRs;
- ordinary merge conflicts resolvable from the approved source;
- branch creation and normal base synchronization;
- updating an existing task PR instead of creating a duplicate;
- implementation defects discovered during shipping.

Human approval applies to the approved behavior and scope, not every correction, commit, conflict, or CI failure.

# Genuine stop conditions

Stop only when continuing requires:

- changing approved user-visible behavior;
- changing component, service, deployment, or operational ownership;
- inventing or changing a public API, protocol, schema, or persistence model;
- selecting an unapproved compatibility, migration, rollout, recovery, or retention policy;
- changing authentication, authorization, tenant isolation, credential lifecycle, or trust boundaries;
- adding an unapproved service, database, queue, provider, worker, or infrastructure resource;
- choosing between conflicting approved sources;
- performing an unapproved destructive or irreversible action;
- overwriting unrelated user work that cannot be separated safely;
- unavailable credentials, permissions, external approval, or required external access.

Use `DESIGN_DRIFT` when a new material design decision is required.

Use `BLOCKED` only when no safe autonomous execution path remains.

An implementation, review, Git, branch, PR, or CI difficulty is not itself a blocker.

# Delivery invariants

Maintain:

1. One approved source and selected scope.
2. One repository, worktree, topic branch, and task PR.
3. No unresolved `MUST_FIX` before shipping.
4. No unrelated scope or destruction of user work.
5. Every correction maps to the approved source.
6. Advisories remain non-blocking.
7. No secret exposure.
8. No force push, rebase, amend, history rewrite, merge, deployment, tag, or release.
9. No duplicate PR for the same task branch.
10. Current repository and provider state overrides earlier summaries.

# Resume and state reconstruction

At the start and before every mutating phase, inspect:

- repository, worktree, branch, base, upstream, and remote;
- staged, unstaged, untracked, and unrelated changes;
- commits and diff relative to base;
- selected design status and scope;
- existing branches and commits for the same task;
- open, Draft, ready, closed, and merged PRs for the relevant head branch;
- current validation, review, CI, and preview state.

Determine the earliest incomplete phase:

- no implementation → `IMPLEMENT`;
- partial implementation → `IMPLEMENT`;
- complete unvalidated implementation → `VALIDATE`;
- validated but unreviewed implementation → `REVIEW`;
- unresolved approved-scope findings → `CORRECT`;
- clean reviewed commits without PR → `SHIP`;
- existing Draft PR with new changes → `VALIDATE`;
- clean current Draft PR → inspect CI and report;
- implementation already merged and satisfying the scope → `NO_CHANGES_REQUIRED`.

Do not restart completed valid work.

# IMPLEMENT

Follow `implement-approved` for the exact selected scope.

Implementation must:

- use the smallest maintainable solution;
- preserve unrelated user work;
- remain traceable to the approved source;
- test changed behavior proportionally;
- resolve in-scope defects autonomously;
- leave changes uncommitted and normally unstaged.

Existing branches, commits, and PRs are implementation evidence, not automatic blockers.

Reuse compatible existing work and avoid duplicate implementations.

# VALIDATE

Confirm that required focused and repository-mandated checks ran against the current candidate.

Run missing or stale checks only.

Classify results:

- `PASS`
- `FAIL`
- `BLOCKED`
- `NOT RUN`

A code-related failure returns to autonomous correction when it remains inside approved scope.

A non-essential environmental limitation does not stop the rest of delivery. Record it accurately.

Any material candidate change invalidates prior validation evidence.

# REVIEW

Follow `review-gate` against the complete candidate.

Report the actual review mode:

- `isolated context`;
- `read-only review agent`;
- `same context`.

Review findings retain separate:

- severity: `P0`–`P3`;
- disposition: `MUST_FIX` or `ADVISORY`;
- correction authority: `APPROVED_SCOPE` or `NEW_DECISION_REQUIRED`.

Handle results:

- `PASS` with or without advisories → proceed.
- `MUST_FIX + APPROVED_SCOPE` → enter `CORRECT`.
- `MUST_FIX + NEW_DECISION_REQUIRED` → stop with `DESIGN_DRIFT`.
- `BLOCKED` → resolve the review limitation autonomously when possible; otherwise stop.

Do not correct advisories automatically. Carry them into the Draft PR as non-blocking disclosures.

# CORRECT

Automatically correct eligible findings when:

- they are concrete;
- they map to the approved source;
- they were introduced or made reachable by the current candidate;
- they require no new product or architecture decision.

For each correction round:

1. Freeze the exact findings to correct.
2. Apply the smallest corrections through `implement-approved`.
3. Run affected validation.
4. Review the complete changed candidate again.
5. Continue when the findings are resolved.

Use one shared correction count across implementation, review, final review, CI, and shipping failures.

Default maximum: 3 rounds.

Do not stop after the first failed correction.

Stop with `PARTIALLY_COMPLETED` only when:

- the correction limit is exhausted;
- the same root defect survives targeted correction;
- no further safe autonomous path remains.

Do not spend correction budget on advisories.

# FINAL REVIEW

After corrections, perform a final review of the complete candidate.

When the initial review was complete, clean, and the candidate did not change afterward, it may serve as the final review.

Any implementation change requires:

```text
affected validation
→ review
→ final candidate confirmation
```

Before shipping require:

- no unresolved `MUST_FIX`;
- no unresolved approved acceptance violation;
- no required code-related validation failure;
- no real secret exposure;
- no unexplained scope expansion;
- complete final-candidate review.

# SHIP

Follow `ship-pr` after successful validation and review.

Shipping may:

- create or switch to one clear topic branch;
- reuse the existing authoritative task branch;
- synchronize with the confirmed base through a normal merge when required;
- resolve ordinary conflicts using the approved source;
- stage exactly intended paths;
- inspect the staged diff;
- create cohesive new commits;
- push normally;
- create or update exactly one Draft PR;
- query current CI and preview state.

Shipping must not:

- edit product behavior except through a return to `CORRECT`;
- amend or rewrite existing commits;
- rebase;
- reset or clean;
- force-push;
- merge the PR;
- mark the PR ready;
- enable auto-merge;
- deploy, tag, or release.

## Existing branches and PRs

Do not stop merely because another branch or PR exists.

When one existing branch or PR clearly represents the same task:

- inspect it;
- reuse or reconcile its valid work;
- update it instead of creating a duplicate;
- preserve its human-written description and review history.

Return `BLOCKED` only when:

- multiple branches or PRs represent conflicting approved sources;
- the authoritative task branch cannot be determined safely;
- a closed or merged PR creates an ambiguous continuation target;
- required remote permission is unavailable.

## Base synchronization and conflicts

Being behind the base is not itself a blocker.

When repository policy or mergeability requires synchronization:

1. merge the confirmed base normally;
2. resolve ordinary conflicts from the approved source and repository behavior;
3. rerun affected validation;
4. rerun review;
5. push normally.

Do not rebase or force-push.

Stop only when conflict resolution requires a new material decision or would overwrite inseparable user work.

## CI failures

After pushing, query current CI.

When CI fails because of the implementation:

1. return to `CORRECT`;
2. apply the smallest in-scope fix;
3. revalidate;
4. rereview;
5. commit and push normally;
6. update the same Draft PR.

When CI is pending, report it as pending.

When a non-essential check is unavailable for environmental reasons, keep the PR Draft and disclose the limitation.

# Draft PR contract

Create or update exactly one Draft PR.

Include:

- approved source and approval basis;
- delivered scope and explicit non-goals;
- material implementation decisions;
- validation results;
- review mode and final verdict;
- correction count;
- non-blocking advisories;
- API, schema, configuration, migration, compatibility, deployment, and operational impact when applicable;
- known environment limitations;
- risks and rollback;
- preview URL when verified.

Do not include:

- secrets;
- raw sensitive logs;
- private local paths;
- unsupported success claims;
- claims of isolated review when it was not isolated.

# Terminal status

Return exactly one:

- `COMPLETED`  
  The selected scope is implemented, validated, reviewed, pushed normally, and represented by exactly one Draft PR.

- `PARTIALLY_COMPLETED`  
  Useful delivery work exists, but the correction limit or a genuine unresolved implementation issue prevents completion.

- `NO_CHANGES_REQUIRED`  
  The selected scope is already fully satisfied and no new delivery is needed.

- `DESIGN_DRIFT`  
  Continuing requires a new material design decision.

- `BLOCKED`  
  Continuing requires unavailable authority, unsafe destruction of user work, or resolution of an ambiguous source, repository, branch, or remote state.

Do not use `BLOCKED` for ordinary implementation, review, validation, branch, conflict, PR, or CI work that can be resolved within approved scope.

# Successful completion conditions

Return `COMPLETED` only when:

1. The selected source is `Approved`.
2. The selected scope is complete.
3. Required local validation passed.
4. No unresolved `MUST_FIX` remains.
5. Final review covers the current candidate.
6. A normal non-force push succeeded.
7. Exactly one Draft PR exists for the correct branch and base.
8. Current CI was queried.
9. No merge, deployment, release, force push, or history rewrite occurred.
10. Remaining worktree state is reported accurately.

CI may remain pending when the PR is Draft, provided no known code-related failure remains.

# Final response

```markdown
# Delivery result

**Status:** COMPLETED / PARTIALLY_COMPLETED / NO_CHANGES_REQUIRED / DESIGN_DRIFT / BLOCKED

## Approved source

- Source:
- Original status:
- Approval basis:
- Delivered scope:
- Explicit non-goals:

## Repository

- Repository:
- Worktree:
- Base:
- Branch:
- Remote:

## Workflow

| Phase        | Result | Attempts |
| ------------ | ------ | -------: |
| Precheck     |        |          |
| Implement    |        |          |
| Validate     |        |          |
| Review       |        |          |
| Correct      |        |          |
| Final review |        |          |
| Ship         |        |          |

## Implementation

Summarize delivered behavior by approved requirement.

## Autonomous resolutions

List implementation defects, review findings, conflicts, branch or PR reconciliation, and CI failures resolved automatically.

## Review

- Review mode:
- Initial verdict:
- Corrective rounds:
- Final verdict:
- Advisories:

## Validation

- PASS:
- FAIL:
- BLOCKED:
- NOT RUN:

## Commit

- Commit:
- Message:
- Files:

## Pull request

- PR:
- State:
- Base ← Head:
- Existing or newly created:
- Preview:

## CI

- Passing:
- Pending:
- Failing:

## Remaining worktree state

## Risks or required human action

Include only genuine material decisions, unavailable authority, or unresolved unsafe state.

## Next safe action

Give exactly one:

- Review the Draft PR.
- Run `$design-change` for the stated material decision.
- Resolve the stated permission or external-access blocker.
- Resolve the stated ambiguous or inseparable repository state.
- Continue the same delivery after the stated blocker is removed.
```

Never claim that the PR was merged, deployed, released, or approved for production.
