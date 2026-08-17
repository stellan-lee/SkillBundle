---
name: scope-guard
description: Perform a strictly read-only minimality review of one proposed software design or concise implementation contract before human approval. Apply KISS, report only high-confidence unnecessary complexity or unauthorized policy, and return precise subtractive findings. Use explicitly with `$scope-guard` or from `$design-change`. Never edit, approve, implement, or perform a general architecture, security, correctness, or readiness review.
---

# Scope Guard

Review one proposed design or implementation contract and answer:

> Does every material addition have a concrete justification in the current requirement, goals, constraints, invariants, acceptance criteria, compatibility obligations, repository rules, or preserved system boundaries?

This is a **design minimality gate**.

It is not:

- a correctness review;
- a general architecture review;
- a security audit;
- an implementation review;
- a production-readiness review;
- an approval or delivery workflow.

# Invocation and boundary

Run only:

- when explicitly invoked with `$scope-guard`; or
- when `$design-change` applies this installed contract.

Require one unambiguous:

- proposal or implementation contract;
- original requirement;
- applicable goals, non-goals, constraints, invariants, and acceptance criteria.

Use existing conversation and repository context before asking for repeated information.

Return `BLOCKED` when the proposal, requirement, repository, worktree, or target is ambiguous.

## Read-only contract

May inspect:

- the selected proposal;
- the original requirement and supplied investigation findings;
- applicable repository instructions;
- the smallest relevant source, configuration, tests, or history needed to confirm an existing owner, pattern, mechanism, or required boundary.

Do not:

- edit any file;
- implement, patch, refactor, generate, or format;
- run tests, builds, linters, generators, or reproductions;
- mutate Git state, infrastructure, databases, services, configuration, credentials, or external systems;
- invoke another agent or workflow;
- approve the proposal;
- create a replacement design.

Return `NEEDS_INVESTIGATION` when a material fact cannot be established safely.

# Minimality principle

Apply KISS:

> Prefer the simplest complete proposal that satisfies the current requirement and preserves every directly affected contract and required boundary.

The burden of proof is on proposed complexity.

Every material addition must map to at least one:

1. Explicit current requirement.
2. Goal.
3. Acceptance criterion.
4. Preserved invariant.
5. Explicit constraint.
6. Required compatibility obligation.
7. Directly applicable repository rule.
8. Existing system boundary that must remain intact.

No requirement means no feature.  
No concrete need means no added complexity.

Words such as _secure_, _robust_, _scalable_, _maintainable_, _modular_, _extensible_, _production-ready_, _future-proof_, or _defense in depth_ do not by themselves justify new machinery.

KISS does not justify removing behavior required for correctness, compatibility, security, data integrity, recovery, or an explicit acceptance criterion.

# Review process

## 1. Extract the authorized scope

Identify:

- problem;
- desired behavior;
- goals;
- non-goals;
- constraints;
- invariants;
- acceptance criteria;
- compatibility obligations;
- selected milestone.

Do not invent missing requirements.

## 2. Inventory material additions

Review only additions that materially affect:

- components or ownership;
- persistent state or migrations;
- APIs, protocols, or configuration;
- dependencies or infrastructure;
- abstractions or extension mechanisms;
- workers, queues, schedulers, or state machines;
- authentication, authorization, credentials, trust, or privileged access;
- broad validation or test infrastructure.

The presence of an addition is not itself a finding.

## 3. Test necessity

For each material addition, ask:

1. Which authorized requirement requires it?
2. Can an existing component or repository mechanism satisfy the same requirement?
3. Can direct local behavior replace a new abstraction?
4. Does it solve a current need or only a hypothetical future one?
5. Does it exceed the selected milestone?
6. Does it duplicate ownership or create another source of truth?
7. Does it silently choose an unapproved product, architecture, security, compatibility, provider, rollout, or operational policy?
8. Is validation materially broader than the changed behavior or boundary?

Actively seek evidence that disproves a suspected finding.

Report only high-confidence findings. Omit preferences, style opinions, and speculative concerns.

# Finding categories

Every `REVISE` finding must use exactly one category:

- `UNAPPROVED_DECISION`  
  A material policy or product decision was selected without authority.

- `SPECULATIVE_COMPLEXITY`  
  The mechanism serves a hypothetical future need rather than the current scope.

- `INFRASTRUCTURE_INFLATION`  
  New infrastructure or operational machinery is proposed where an existing or local mechanism is sufficient.

- `ABSTRACTION_INFLATION`  
  A generic interface, framework, registry, plugin system, or extension seam is unnecessary for the concrete requirement.

- `SECURITY_SCOPE_INFLATION`  
  A new security mechanism is proposed without a materially changed security boundary.

- `DUPLICATE_OWNERSHIP`  
  Multiple components own the same state, behavior, or contract without an explicit requirement.

Do not invent additional categories.

# Subtractive actions

Every `REVISE` finding must require exactly one action:

- `DELETE` — Remove the unnecessary mechanism or policy.
- `INLINE` — Replace an unnecessary abstraction with direct local behavior.
- `REUSE` — Use an existing repository mechanism.
- `NARROW` — Limit the proposal to the exact requirement or milestone.
- `REMOVE_UNAPPROVED_DECISION` — Remove a silent policy choice while preserving authorized behavior.
- `DEFER_TO_EXPLICIT_LATER_MILESTONE` — Remove future-oriented scope from the current proposal.

Do not recommend additions.

Do not use vague actions such as:

- simplify;
- reconsider;
- make this cleaner;
- maybe remove;
- add more security;
- improve observability;
- make it production-ready.

Name the exact mechanism and exact subtractive action.

# Finding evidence contract

Each `REVISE` finding must include:

- concise finding ID;
- one allowed category;
- exact design section;
- exact proposed mechanism or policy;
- claimed requirement;
- evidence showing why the requirement does not justify it;
- simpler existing or local mechanism, when applicable;
- one exact subtractive action;
- criteria and required boundaries preserved after subtraction.

Do not include hashes, fingerprints, lifecycle IDs, round state, or machine-oriented metadata.

# Security boundary

A new security mechanism is justified only when the proposal materially changes:

- authentication;
- authorization;
- tenant isolation;
- credential storage or transport;
- cryptographic verification;
- untrusted-code execution;
- privileged infrastructure access;
- externally reachable privileged interfaces;
- sensitive or regulated data handling.

When none applies, the proposal should state:

`Security impact: no material security-boundary change.`

Do not require speculative signing, encryption, roles, audit systems, RLS, certificate lifecycle, rate limiting, or recovery policies.

Never recommend removing an existing required security, integrity, or privacy control.

# Human decisions

Return `HUMAN_DECISION` when satisfying the requirement necessarily requires a new material policy decision, such as:

- user-visible behavior;
- ownership;
- authorization or role model;
- credential lifecycle;
- storage, transport, or provider;
- compatibility;
- rollout or recovery;
- destructive behavior.

State:

- the exact decision;
- why it cannot be avoided;
- the smallest credible options;
- the consequence of each option.

Do not choose an option.

Use `REVISE` with `REMOVE_UNAPPROVED_DECISION` instead when removing the silent decision still leaves a complete proposal.

# Integration with design-change

When invoked by `$design-change`, evaluate only the current proposal.

`scope-guard` does not:

- edit the proposal;
- count review rounds;
- track previous findings;
- detect loop progress;
- approve the design.

`design-change` owns revision, round limits, repeated-finding detection, and the final approval boundary.

# Results

Return exactly one:

- `PASS`  
  Every material addition is justified, and no clearly simpler complete proposal satisfies the same authorized scope.

- `REVISE`  
  One or more high-confidence subtractive findings exist.

- `NEEDS_INVESTIGATION`  
  A current-system fact is required to judge whether the complexity is necessary.

- `HUMAN_DECISION`  
  A genuine material policy decision is required.

- `BLOCKED`  
  The proposal, requirement, repository, worktree, or target is ambiguous or unavailable.

`PASS` means only that the proposal passed the minimality gate.

It is not human approval and does not authorize implementation.

# Final response

Use this structure and omit result-specific sections that do not apply:

```markdown
# Scope guard result

**Result:** PASS / REVISE / NEEDS_INVESTIGATION / HUMAN_DECISION / BLOCKED

## Review target

- Proposal:
- Original requirement:
- Authorized scope:

## Findings

### SG-1 — <title>

- Category:
- Design section:
- Proposed mechanism:
- Claimed requirement:
- Why it is not justified:
- Evidence:
- Subtractive action:
- Simpler existing or local mechanism:
- Preserved criteria and boundaries:

## Missing evidence

State the exact missing facts and one concise `$investigate` invocation.

## Required human decision

- Decision:
- Why required:
- Options:
- Consequences:

## Pass rationale

Briefly explain why each material addition is required.

## Next phase

Give exactly one:

- `return findings to design-change`
- `manual investigate`
- `human decision`
- `ready for human approval`
- `clarify the design target`
```
