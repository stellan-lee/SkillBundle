---
name: design-change
description: Decide whether an understood software change needs a formal design and, when required, create or revise the smallest complete, evidence-backed proposal before human approval. Use only when explicitly invoked with `$design-change`. Apply the installed read-only `scope-guard` to remove unnecessary complexity. For clear local changes, return `NO_DESIGN_REQUIRED` with a concise implementation contract. Modify design documentation only; never investigate broadly, implement, self-approve, or mutate runtime systems.
---

---

# Design Change

Create the minimum human-readable decision artifact needed before implementation.

This skill answers:

- Is a formal design required?
- What behavior or boundary changes?
- What is the simplest complete solution?
- What exactly must a human approve?

## Boundaries

Require explicit `$design-change` invocation and exactly one requirement and design target.

This skill may read relevant repository evidence and create or revise one design document.

Do not:

- edit product code, tests, manifests, migrations, dependencies, or CI;
- implement, deploy, or mutate runtime systems;
- perform a broad investigation;
- approve the proposal;
- continue automatically into implementation;
- create workflow state, hashes, fingerprints, guard ledgers, or machine-oriented lifecycle metadata.

Return `BLOCKED` when the repository, requirement, target, or approval scope is ambiguous.

# Design principles

Apply these rules in order:

1. **KISS:** Choose the simplest complete design that satisfies the current requirement.
2. Prefer changing an existing component over adding a new component.
3. Prefer an established repository pattern over a new abstraction.
4. Prefer a local change over a new cross-component contract.
5. Do not design for hypothetical future requirements.
6. Do not introduce new state, infrastructure, services, workers, queues, dependencies, configuration, or migrations unless required.
7. Preserve existing contracts and controls unless changing them is explicitly required.
8. Optional improvements must not become required scope.

KISS means the smallest solution that remains correct, compatible, secure where applicable, and recoverable where required.

# Decide whether design is required

A formal design is required when the change materially affects:

- behavior with multiple valid interpretations;
- component, service, deployment, or operational ownership;
- public API, protocol, schema, persistence, or migration;
- authentication, authorization, tenant isolation, or credentials;
- cross-component retries, ordering, concurrency, state, or idempotency;
- rollout, backward compatibility, removal, or recovery;
- external providers;
- destructive or difficult-to-reverse behavior.

Otherwise return `NO_DESIGN_REQUIRED`.

Typical no-design changes include:

- null or input normalization;
- focused error propagation;
- UI copy or style corrections;
- fixture or test corrections;
- local configuration corrections;
- compatibility with an established contract;
- an unambiguous local defect with one obvious correction.

For `NO_DESIGN_REQUIRED`, create no design document and return:

```markdown
## Implementation contract

- Status: Proposal
- Observed problem:
- Exact desired behavior:
- Included scope:
- Explicit exclusions:
- Preserved contracts and controls:
- Likely affected subsystem:
- Smallest regression coverage:
- Direct validation:
- Security impact:
```

Stop for human approval.

# Evidence requirement

Before designing, establish:

- current behavior;
- concrete problem;
- desired observable behavior;
- affected owner and boundary;
- relevant constraints and compatibility requirements.

Classify important statements as:

- **Confirmed fact**
- **Strong inference**
- **Assumption**
- **Unknown**
- **Proposed decision**

Use supplied investigation findings when available. Inspect only the smallest relevant repository paths needed to understand the decision.

Return `NEEDS_INVESTIGATION` when a material fact such as the root cause, runtime path, current owner, persistence behavior, or compatibility contract is missing or contradictory.

State the exact missing evidence and recommend one concise `$investigate` invocation. Do not invoke it automatically.

# Define the problem contract

State:

- current behavior;
- concrete problem;
- desired behavior;
- measurable goals;
- explicit non-goals;
- applicable constraints;
- preserved invariants.

Replace vague words such as _robust_, _scalable_, _secure_, _maintainable_, or _production-ready_ with measurable behavior.

No requirement means no feature. No concrete need means no added complexity.

# Resolve material decisions only

Design only decisions involving:

- behavior or ownership;
- public contracts;
- persistence or migration;
- trust or credential boundaries;
- cross-component state or retry behavior;
- compatibility, rollout, or recovery;
- difficult-to-reverse choices.

Compare alternatives only when there is a real decision.

Return `HUMAN_DECISION` when an unapproved product or architecture choice is required. State the exact decision and credible options instead of choosing silently.

# Security impact

Add security design only when the change materially affects:

- authentication or authorization;
- tenant isolation;
- credential storage or transport;
- cryptographic verification;
- privileged or untrusted execution;
- externally reachable privileged interfaces;
- sensitive or regulated data.

Otherwise state:

`Security impact: no material security-boundary change.`

Do not add speculative hardening.

# Write the smallest useful design

Use only sections that apply:

```markdown
# <Title>

Status: Proposal

## Summary

## Problem and current behavior

## Goals

## Non-goals

## Constraints and preserved invariants

## Proposed change

## Ownership and boundaries

## Alternatives considered

## Security impact

## Compatibility, migration, and recovery

## Complexity introduced

## Acceptance criteria

## Implementation contract

## Validation

## Risks and open questions

## Scope review
```

Omit irrelevant or empty sections.

The design must describe observable behavior, ownership, affected contracts, state transitions, and failure behavior without becoming line-by-line implementation instructions.

In `Complexity introduced`, list only applicable additions:

- components;
- persistent state;
- migrations;
- dependencies;
- configuration;
- infrastructure;
- credentials or trust;
- workers or queues.

Use `None` when no complexity is added. Every non-empty item must map directly to a goal, constraint, acceptance criterion, preserved invariant, or compatibility requirement.

# Scope review

For a formal design, apply the installed read-only `scope-guard`.

If no usable canonical `scope-guard` is available, return `SCOPE_GUARD_UNAVAILABLE`. Do not invent a replacement.

Use a maximum of three rounds unless the invocation specifies a value from 1 through 5.

The review is subtractive. Ask:

1. Does every proposed change map to a requirement or invariant?
2. Can an existing component satisfy the requirement?
3. Can any component, abstraction, state, dependency, configuration, service, worker, queue, or migration be removed?
4. Is the design solving a current requirement or a hypothetical future need?
5. Did an optional improvement become required scope?
6. Does the proposal use the fewest reasonable moving parts?

On revision, apply only the guard's targeted subtractive findings. Do not broaden the proposal.

If the review passes, keep `Status: Proposal` and add:

```markdown
## Scope review

- Result: Passed
- Simplifications made: <summary or None>
- Remaining decisions: None
```

Return `SCOPE_REVIEW_BLOCKED` if the round limit is reached, the same issue remains after targeted revisions, or the design oscillates without progress.

Do not write guard rounds or internal mechanics into the design.

# Human approval

Never self-approve.

Explicit human approval changes only:

`Status: Proposal` → `Status: Approved`

Do not modify other design content while recording approval.

If substantive content changes after approval, return the status to `Proposal`, repeat scope review when material, and require approval again.

Approval applies only to the unchanged documented scope. It does not authorize deployment or later scope expansion.

# Validation

Before completion:

- inspect the complete document and diff;
- confirm only authorized documentation changed;
- run safe documentation checks such as `git diff --check`;
- inspect final Git status;
- check links and diagrams when applicable;
- avoid commands that write repository or external state;
- do not expose secrets.

# Terminal status

Return exactly one:

- `READY_FOR_APPROVAL`
- `NO_DESIGN_REQUIRED`
- `APPROVED_RECORDED`
- `NEEDS_INVESTIGATION`
- `HUMAN_DECISION`
- `SCOPE_GUARD_UNAVAILABLE`
- `SCOPE_REVIEW_BLOCKED`
- `BLOCKED`

Never continue into implementation automatically.

# Final response

```markdown
# Design result

**Status:** <terminal status>

## Decision

State whether a formal design was required and why.

## Design or implementation contract

- File:
- Approval status:
- Change type:

## Problem and desired behavior

## Recommended change

## Scope

- Included:
- Excluded:

## Security impact

## Complexity introduced

## Scope review

- Result:
- Simplifications made:
- Remaining decisions:

## Validation

## Files changed

## Next safe mode
```

The next safe mode must be exactly one of:

- human approval;
- one concise `$investigate` invocation;
- human decision;
- repair `scope-guard`;
- revise the design;
- clarify the target;
- the separate approved-delivery skill with the exact approved design path.
