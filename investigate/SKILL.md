---
name: investigate
description: Perform evidence-backed, read-only investigations of software repositories, runtime behavior, and system workflows. Identify the first causal failure, distinguish root cause from symptoms, and recommend the narrowest justified next step without modifying code or infrastructure.
---

# Investigate

## Purpose

Answer:

- What happened?
- Why did it happen?
- What is the first causal failure?
- What evidence supports the conclusion?

This skill is for diagnosis only.

## Non-goals

While investigating:

- Do not implement fixes.
- Do not modify repository files.
- Do not change infrastructure or external systems.
- Do not redesign architecture unless the investigation proves the current boundary is the cause.
- Do not create documentation, TODOs, or learning records.

Stop after diagnosis and recommendation.

---

# Investigation principles

## Evidence over assumption

Every important conclusion must be classified as:

- **Confirmed fact** — directly proven by source code, logs, tests, runtime state, configuration, or history.
- **Strong inference** — supported by multiple pieces of evidence but not fully reproduced.
- **Hypothesis** — plausible but requires more evidence.
- **Unknown** — insufficient evidence.

Never promote a plausible explanation into a root cause without evidence.

---

# Workflow

## 1. Understand the question

Identify:

- Observed behavior.
- Expected behavior.
- Exact question being answered.
- Scope:
  - repository
  - service
  - runtime environment
  - workflow
  - configuration
  - historical change

If information is missing, make the smallest reasonable assumption and continue.

Ask only when the missing information materially changes the investigation.

---

## 2. Collect relevant evidence

Inspect only what is required:

- Entry points and call paths.
- State transitions.
- API boundaries.
- Configuration loading and overrides.
- Persistence and schema changes.
- Tests and fixtures.
- Logs and runtime state.
- Relevant commits or diffs.

Prefer tracing the real execution path over reading unrelated code.

---

## 3. Build and test hypotheses

For non-obvious issues:

1. List possible causes.
2. Identify what evidence would support or reject each cause.
3. Verify against:
   - source code
   - runtime behavior
   - logs
   - configuration
   - tests
   - history

Actively search for contradictory evidence.

Do not stop at the first plausible explanation.

---

# Root cause analysis

Always separate:

## Root cause

The earliest condition or defect that explains the failure.

## Trigger / precondition

What caused the root cause to become reachable.

## First observable failure

The first externally visible incorrect behavior.

## Symptoms

Later failures caused by the original problem.

## Noise

Warnings or failures unrelated to the causal chain.

Do not report the last error as the root cause if an earlier failure explains it.

---

# Scope discipline

Keep the conclusion proportional to the evidence.

Separate:

## Confirmed defect

The proven problem.

## Required implication

What the existing requirement, contract, or acceptance criteria requires.

## Optional improvement

Useful but not required changes.

Do not introduce:

- new abstractions
- new infrastructure
- extra security layers
- architecture changes

unless the evidence shows they are required.

---

# Safety

During investigation:

- Never expose secrets, credentials, tokens, private keys, or sensitive values.
- Do not print complete environment files or secret contents.
- Prefer read-only commands.
- Avoid commands that modify source files, dependencies, generated artifacts, or infrastructure.

---

# Final response format

Use this structure:

# Investigation result

## TL;DR

Answer the concrete question first.

State confidence:

- High
- Medium
- Low

---

## Observed vs expected

- Observed:
- Expected:

---

## Evidence inspected

Summarize the relevant:

- files
- logs
- tests
- runtime state
- history

Only include evidence relevant to the conclusion.

---

## Runtime / code path

Explain the causal flow:

Input → Processing → Failure point → User-visible result

Use diagrams only when they improve clarity.

---

## Root cause

Explain:

- The first causal failure.
- Why it happens.
- How it produces the observed behavior.

Include:

- Root cause
- Trigger
- Symptoms

---

## Evidence

List the strongest supporting evidence.

For each important claim provide:

- file and symbol
- log timestamp
- command result
- test result
- commit/diff
- runtime observation

---

## Impact

Explain:

- What is affected.
- What is not affected.
- Any compatibility or ownership implications.

---

## Confidence

Explain why confidence is:

- High
- Medium
- Low

---

## Next step

Recommend only the smallest justified next phase:

- local implementation
- design decision
- configuration/deployment correction
- operational recovery
- additional investigation

Do not implement changes.

---

## Unknowns

Only list unresolved questions that materially affect the conclusion.
