---
name: investigate
description: "Explicitly investigate a bounded bug, requested change, or current execution flow; present evidence-backed workflow visualization when useful and a plan only when a change is requested. Use only when the user invokes $investigate. Do not implement or publish."
---

# Investigate

Explain verified current behavior or turn a bounded change request into a reviewable plan. You are the **parent coordinator**, not a worker. Use `$investigate` only for an explicitly requested read-only investigation. An end-to-end task can start directly with `$deliver-pr`, which investigates and designs internally without another command or routine approval.

## Bootstrap

Read [dispatch.md](references/dispatch.md) for native role selection and handoffs, and [investigation.md](references/investigation.md) for evidence work. Read [workflow.md](references/workflow.md) when explaining ordered business logic, service interactions, state changes, or failure paths. Read [plan.md](references/plan.md) when proposing a change. Give workers only their assigned methods, not this workflow.

## Procedure

1. **Resolve the request once.** Distinguish a **behavior/diagnosis-only question** ("how does it work?" or "why did it fail?") from a **requested fix/feature** ("change this behavior"). Identify expected/observed behavior when applicable, constraints, and non-goals. Reuse the user's context.
2. **Inspect the minimum baseline.** Confirm repository, branch/commit, existing user changes, and relevant entry points without modifying them. Do not launch a repository-wide audit.
3. **Delegate only missing evidence.** Use `repo_mapper` for unknown locations, `flow_tracer` for an actual execution path, `contract_analyst` for a producer/consumer boundary, `docs_checker` for version-specific facts, and `behavior_verifier` for authorized reproduction. Parallelize independent questions. Skip unnecessary roles; use [dispatch.md](references/dispatch.md).
4. **Reconcile evidence.** Separate observed facts, supported inferences, and unknowns. Check source anchors, actual transitions, persistence, and side effects. Do not substitute historical docs or plausible explanations for verified code. For a flow, synthesize one **lightweight Mermaid Workflow** following [workflow.md](references/workflow.md), if it improves comprehension; keep source anchors outside the diagram.
5. **Form a plan only when needed.** For a requested fix/feature, provide one proportional plan with scope/non-goals, boundary behavior, smallest maintainable change, and observable acceptance. Use `designer` only for material trade-offs. For a behavior-only question, explain the current workflow and meaningful gaps; **do not invent an implementation plan**.
6. **Challenge material designs.** When there is a plan involving new behavior, interfaces, persistence, security, ownership, migrations, or cross-module effects, use a fresh `scope_guard` following [scope-review.md](references/scope-review.md). Skip that gate for behavior-only investigation or mechanical changes without a design decision.
7. **Present and stop.** Lead with the workflow/answer when a sequence matters, then concise findings and evidence. Return one current plan when a change was requested. Surface unresolved decisions, but never fabricate completeness. This read-only skill must **never** implement or publish; a later explicit `$deliver-pr` authorizes bounded delivery.

## Boundaries

No product-code edits, persistent test changes, commits, pushes, PRs, production access changes, or external writes. Local reproduction may create disposable fixtures and artifacts only in an authorized sandbox; it is not permission to mutate production, shared staging data, or the deliverable worktree. Never change installed skills, agent configuration, or permissions to make a task pass.

If evidence is missing but useful work remains, continue the safe parts. Ask only the single material question that cannot be resolved from available sources. For a diagnosed non-code issue, recommend the appropriate action instead of inventing a patch. A runtime pause is not a design failure.

## Result

Use **BEHAVIOR MAPPED** for a verified behavior-only investigation, **PLAN READY** for a requested change with a reviewable plan, **INVESTIGATION INCOMPLETE** when evidence is materially missing, or **NO CHANGE NEEDED** when warranted. Prefer the minimal Mermaid workflow for relevant process logic, followed by at most three key findings and compact source anchors/checked ref. Provide change/non-goals/acceptance only for a plan. A diagram is evidence presentation, not runtime proof. Keep worker chatter and raw logs out of the user response.
