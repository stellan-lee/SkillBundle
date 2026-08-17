---
name: implement-approved
description: Implement the most recent complete design or implementation contract from the current session, or one explicitly selected source, as the smallest maintainable and requirement-traceable working-tree change. Use only when explicitly invoked with `$implement-approved`. The invocation itself approves the selected Draft or Proposal. Resolve in-scope implementation, validation, and review problems autonomously. Stop only when continuing requires a new material decision, scope expansion, unsafe destruction of user work, or unavailable external authority. Never redesign, publish Git changes, deploy, or mutate live systems.
---

# Implement Approved

Implement one human-approved scope completely and autonomously.

The result must be:

- traceable to the approved source;
- proportionally tested;
- self-reviewed;
- uncommitted;
- normally unstaged;
- ready for independent review.

Do not stage, commit, push, create or update a PR, merge, deploy, tag, or release.

# Resolve the implementation source

Require explicit `$implement-approved` invocation.

Resolve exactly one source in this order:

1. An exact design path or complete implementation contract explicitly supplied in the invocation.
2. Otherwise, the most recent complete design or implementation contract created or materially revised by `$design-change` in the current session.
3. Otherwise, one explicitly selected milestone from that source.

Examples:

```text
$implement-approved
$implement-approved backend milestone
$implement-approved docs/designs/gateway-removal.md
```

`$implement-approved` without a path means:

> Approve and implement the most recent complete design or implementation contract from this session.

An explicitly supplied source overrides the session default.

Do not select a source merely because it is:

- the newest design file on disk;
- mentioned by a review or guard result;
- found on another branch or PR;
- historically related to the task.

Return `APPROVAL_REQUIRED` only when:

- no complete source is available;
- multiple candidates remain equally plausible;
- the latest source was rejected or abandoned without replacement;
- the requested milestone is ambiguous;
- only a summary, rather than the complete source, is available.

# Record approval

The `$implement-approved` invocation itself is human approval of the selected current content and scope.

When the selected source has `Status: Draft` or `Status: Proposal`:

1. Change only its authoritative status to `Status: Approved`.
2. Do not modify any other design content.
3. Do not rerun `scope-guard`.
4. Continue directly into implementation in the same invocation.
5. Do not pause for another approval.

When it already has `Status: Approved`, begin implementation directly.

Do not require:

- hashes;
- fingerprints;
- comment markers;
- lifecycle blocks;
- approval ledgers;
- timestamps;
- approver IDs;
- scope-guard metadata.

# Operating modes

Support:

- **Full design:** Implement the complete selected scope.
- **Milestone:** Implement only the selected independently implementable milestone.
- **Corrective pass:** Apply concrete authorized findings that preserve the approved design.
- **Continue implementation:** Inspect and complete existing uncommitted work for the selected scope.
- **No-design contract:** Implement the approved concise implementation contract.

Treat selected scope and explicit exclusions as hard boundaries.

# Core autonomy rule

Do not stop merely because implementation encounters a problem.

Resolve the problem autonomously when the correction:

- maps directly to the approved source;
- preserves approved behavior and boundaries;
- does not require a new material product or architecture decision;
- does not expand scope;
- does not destroy unrelated user work;
- is allowed during implementation.

Autonomously handle:

- implementation defects;
- in-scope `MUST_FIX` findings;
- test, build, lint, formatting, type-check, or static-analysis failures caused by the implementation;
- missing approved tests, documentation, configuration, manifests, migrations, or generated files;
- harmless file, symbol, or repository-layout drift;
- partial or incorrect existing implementations;
- ordinary conflicts resolvable from the approved behavior;
- duplicate implementation attempts;
- relevant existing branches, commits, and PRs;
- concrete self-review defects within scope.

Human approval applies to the behavior and scope, not to every implementation correction.

An implementation difficulty is not a blocker.

# Genuine stop conditions

Stop only when continuing requires:

- changing approved user-visible behavior;
- changing component, service, deployment, or operational ownership;
- inventing or changing a public API, protocol, schema, or persistence model;
- selecting an unapproved migration, rollout, recovery, retention, or compatibility policy;
- changing authentication, authorization, tenant isolation, credential lifecycle, or trust boundaries;
- adding an unapproved service, database, queue, provider, worker, or infrastructure resource;
- choosing between conflicting approved sources;
- performing an unapproved destructive or irreversible action;
- overwriting unrelated user work that cannot be separated safely;
- unavailable credentials, permissions, external approval, or required external access.

Use:

- `DESIGN_DRIFT` when a new material design decision is required;
- `BLOCKED` when an external or safety boundary prevents further work.

# Authorization boundary

This skill may:

- read repository instructions, designs, code, tests, configuration, documentation, manifests, migrations, CI, history, diffs, branches, and related PR evidence;
- edit files required by the approved scope;
- add or update behavior-focused tests;
- update required documentation, configuration, manifests, migrations, generated files, and CI validation;
- run local non-destructive formatters, tests, builds, linters, type checks, and static analysis;
- fix concrete in-scope defects found during implementation, validation, or self-review;
- reuse applicable work from existing branches, commits, or PRs.

This skill must not:

- create or revise product or architecture design;
- expand feature scope;
- invent unsupported APIs, schemas, protocols, policies, security models, or infrastructure;
- perform unrelated refactors, dependency upgrades, renames, cleanup, hardening, or formatting sweeps;
- invoke `$investigate`, `$design-change`, `scope-guard`, `review-gate`, or another workflow automatically;
- stage, commit, push, merge, create or update a PR, deploy, tag, or release;
- mutate live databases, clusters, cloud resources, production services, credentials, or external systems;
- expose secrets.

# Implementation principles

Apply KISS:

> Choose the smallest maintainable implementation that completely satisfies the approved behavior and repository conventions.

Every behavior change, diff hunk, test, migration, configuration change, and validation step must map to at least one:

1. Approved requirement.
2. Approved goal.
3. Approved invariant.
4. Approved acceptance criterion.
5. Concrete defect introduced by the current implementation.
6. Minimum compatibility work required by the approved behavior.
7. Directly applicable repository rule.

If an edit maps to none, do not make it.

Prefer:

- existing components over new components;
- existing repository patterns over new abstractions;
- direct local behavior over generic frameworks;
- focused tests over broad validation systems;
- precise edits over whole-file rewrites;
- continuing valid existing work over restarting it.

Do not add speculative:

- extension points;
- compatibility modes;
- feature flags;
- services;
- workers or queues;
- persistent state;
- dependencies;
- configuration;
- infrastructure;
- security mechanisms.

Preserve existing authentication, authorization, tenant isolation, integrity, privacy, secret handling, and compatibility controls used by the changed path.

# Workflow

## 1. Establish the working context

Before editing:

- confirm repository root, worktree, and branch;
- read applicable `AGENTS.md` and repository instructions;
- inspect staged, unstaged, untracked, and relevant ignored paths;
- identify existing implementation work and unrelated user work;
- confirm the selected source and scope.

Treat pre-existing changes as user-owned unless clearly part of the selected implementation.

Do not reset, restore, stash, clean, or broadly overwrite work.

Edit around unrelated changes when safe. Stop only when safe separation is impossible.

## 2. Read the complete approved source

Extract:

- goals and non-goals;
- observable behavior;
- ownership and boundaries;
- affected contracts;
- state transitions and failure behavior;
- compatibility and migration requirements;
- required removals;
- acceptance criteria;
- validation requirements;
- material open decisions.

Do not implement from only a summary.

## 3. Build the implementation map

For each approved requirement, identify:

- current state: complete, partial, incorrect, missing, or not applicable;
- relevant files and symbols;
- existing mechanisms to reuse;
- areas that must not change;
- behavior-focused coverage;
- required documentation, configuration, manifests, or migrations;
- focused validation.

For substantial work, present a concise map:

```text
Requirement | Current state | Planned area | Test | Validation
```

This is an implementation checklist, not a new design.

## 4. Reconcile repository reality

Verify:

- referenced components and contracts still exist;
- the source has not been superseded;
- current code does not already satisfy the scope;
- related branches, commits, or PRs do not contain reusable work.

Treat related branches and PRs as evidence, not blockers.

Inspect and reuse applicable work where useful. Avoid duplicate implementations.

Adapt autonomously to harmless drift such as:

- moved files;
- renamed private helpers;
- reorganized tests;
- equivalent repository conventions;
- changed internal layout;
- existing partial implementation.

Return `DESIGN_DRIFT` only when current reality changes a material approved decision.

Return `NO_CHANGES_REQUIRED` when focused validation confirms that the approved behavior already exists.

## 5. Implement the approved behavior

For a bug fix:

1. Add or identify the smallest behavioral regression test.
2. Confirm the failure when practical.
3. Apply the narrowest maintainable correction.
4. Confirm the focused test passes.

For a feature:

- implement the smallest coherent vertical slices;
- validate observable behavior after each important slice;
- reuse existing mechanisms;
- avoid unrelated work.

For a removal or refactor:

- preserve required behavior;
- remove obsolete paths only when approved;
- avoid undesigned compatibility shims;
- add routing or absence coverage when useful.

Keep required source, tests, documentation, configuration, manifests, migrations, and generated files synchronized.

# Autonomous repair loop

When implementation, validation, review, or CI evidence exposes an in-scope problem:

1. Identify the concrete failure.
2. Map the correction to the approved source.
3. Apply the narrowest correction.
4. Rerun affected validation.
5. Reinspect the diff.
6. Continue.

Use the same process for `MUST_FIX` findings.

The severity label does not determine whether human approval is required. The deciding question is:

> Can the correction be derived directly from the approved source and preserved boundaries?

Use at most three targeted repair rounds for the same substantive problem.

Do not stop after the first failed attempt.

After three unsuccessful rounds:

- preserve useful working-tree changes;
- report attempted corrections and current evidence;
- return `PARTIALLY_COMPLETED` when useful work remains;
- return `BLOCKED` only when no safe autonomous path remains.

# Testing

Test observable changed behavior rather than private implementation structure.

Cover:

- the approved happy path;
- the smallest meaningful regression or contract boundary;
- directly affected failure behavior.

Add security, migration, concurrency, retry, frontend, end-to-end, provider, hardware, or infrastructure coverage only when the approved change crosses that boundary or repository rules require it.

Never weaken or delete a valid test merely to make the suite pass.

# Command safety

Before running a command, consider whether it may modify:

- source or generated files;
- lockfiles;
- snapshots or coverage;
- caches;
- services or databases;
- external systems.

Use focused commands and redirect temporary outputs outside the repository when practical.

Do not:

- install global tools;
- update dependencies or lockfiles unless approved;
- run migrations against live or shared databases;
- deploy;
- use production credentials;
- delete pre-existing generated or ignored files.

Inspect Git status after commands that may create files.

Reverse only exact invocation-created artifacts when ownership is certain. Otherwise preserve and report them.

# Validation

Choose validation in this order:

1. Approved acceptance criteria and explicit commands.
2. Applicable repository instructions.
3. Existing task runners or package scripts.
4. Relevant CI commands.
5. Language and framework conventions.

Run focused checks first, then directly applicable repository checks.

Always:

- run `git diff --check`;
- inspect final Git status;
- inspect the complete intended diff;
- confirm every implementation hunk maps to the approved scope;
- check for accidental files and secret exposure.

Classify results:

- **PASS:** Successfully ran against the final implementation.
- **FAIL:** Failed because of the implementation and remains unresolved after repair.
- **BLOCKED:** Could not run because of a verified environment, permission, dependency, or external limitation.
- **NOT RUN:** Irrelevant, unsafe, or outside scope, with a reason.

A blocked non-essential check does not stop other implementation or validation work.

Do not claim a check passed unless it ran successfully against the final state.

# Self-review

Perform one complete review of the final diff.

Check:

- approved-scope traceability;
- behavior and failure handling;
- affected security and compatibility boundaries;
- migrations, configuration, and manifests where applicable;
- test adequacy;
- documentation alignment;
- accidental or temporary files;
- preservation of unrelated work.

Fix concrete in-scope defects autonomously and rerun affected validation.

Self-review does not authorize new features, hardening, abstractions, broader validation requirements, or redesign.

# Completion

Leave implementation changes:

- uncommitted;
- normally unstaged;
- available for independent review.

Return exactly one:

- `COMPLETED` — The selected scope is implemented and directly applicable validation passed.
- `PARTIALLY_COMPLETED` — Useful in-scope work exists, but a genuine unresolved issue remains.
- `NO_CHANGES_REQUIRED` — Current code already satisfies the selected scope.
- `APPROVAL_REQUIRED` — No single complete implementation source can be resolved.
- `DESIGN_DRIFT` — Continuing requires a new material decision.
- `BLOCKED` — Continuing requires unavailable authority or unsafe destruction of inseparable user work.

Do not use `BLOCKED` for ordinary implementation, validation, branch, PR, review, CI, or test problems that can be resolved within scope.

# Final response

```markdown
# Implementation result

**Status:** COMPLETED / PARTIALLY_COMPLETED / NO_CHANGES_REQUIRED / APPROVAL_REQUIRED / DESIGN_DRIFT / BLOCKED

## Approved source

- Source:
- Original status:
- Approval basis:
- Implemented scope:
- Explicit non-goals:

## Repository

- Repository:
- Worktree:
- Branch:

## What changed

Summarize behavior by approved requirement or subsystem.

## Existing work reused

List relevant working-tree work, branches, commits, or PR evidence reused or reconciled.

## Files changed

- Product code:
- Tests:
- Configuration, manifests, or migrations:
- Documentation:

## Traceability

Map implemented behavior and material diff areas to the approved source.

## Autonomous corrections

List implementation defects, validation failures, or `MUST_FIX` findings corrected during this run.

## Scope and security

- Preserved contracts:
- Security impact:
- Complexity introduced:

## Validation

### PASS

### FAIL

### BLOCKED

### NOT RUN

## Self-review

State what was reviewed and list only concrete remaining issues.

## Remaining worktree state

Summarize relevant staged, unstaged, and untracked paths.

## Remaining risks or required human action

Include only genuine unresolved decisions, unavailable authority, or external actions.

## Next safe mode

Give exactly one:

- `review-gate`
- `$design-change` for the stated material design drift
- provide the stated missing complete source
- obtain the stated credential, permission, or external action
- resolve the stated inseparable user-work conflict
```

Do not claim independent approval, shipping readiness, deployment, publication, or completion of unresolved work.
