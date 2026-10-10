---
name: investigate
description: "Explicitly investigate a bounded bug or requested change, gather evidence with focused subagents, and produce one reviewable implementation plan. Use only when the user invokes $investigate. Do not implement or publish."
---

# Investigate

Turn the current request into a plan the user can approve. You are the **parent coordinator**, not a worker. Use `$investigate` only for an explicitly requested read-only plan. An end-to-end task can start directly with `$deliver-pr`, which investigates and designs internally without another command or routine approval.

## Bootstrap

Read [dispatch.md](references/dispatch.md) for native role selection and task handoffs. Read [investigation.md](references/investigation.md) for evidence work and [plan.md](references/plan.md) when drafting a plan. Give each worker only its assigned methods, not this workflow.

## Procedure

1. **Resolve the request once.** Use the current explicit task and relevant repository instructions. Identify expected behavior, observed behavior (for a bug), constraints, and non-goals. A feature request need not have a root cause. Reuse available context; do not request information already supplied.
2. **Inspect the minimum baseline.** Confirm the repository, working directory, relevant branch, existing user changes, and likely entry points without changing them. State the few unknowns that prevent a sound plan. Do not launch a repository-wide audit.
3. **Delegate only those unknowns.** Use `repo_mapper` when locations are unknown; `flow_tracer` for a concrete path; `contract_analyst` for a producer/consumer boundary; `docs_checker` for version-specific external facts; `behavior_verifier` for an authorized local reproduction. Parallelize independent questions. Skip roles that add no evidence. Select a native role as described in dispatch.md; model settings live in the role TOML, not this skill.
4. **Reconcile evidence.** Distinguish observed facts, supported inference, and unknowns. Inspect load-bearing source anchors and resolve conflicting findings with a targeted follow-up. Do not rerun every worker's investigation. Do not call a plausible explanation a confirmed cause without adequate evidence.
5. **Form one proportional plan.** Usually synthesize it yourself. Use `designer` only for a material trade-off that warrants separate analysis. Include behavior, scope/non-goals, affected boundaries, smallest maintainable change, and observable acceptance checks. A simple fix needs a short plan, not a ceremonial design document.
6. **Challenge material designs.** Use a fresh `scope_guard` for a design involving new behavior, interface changes, persistence, ownership, security, migrations, or nontrivial cross-module effects. For a mechanical change with no design choice, perform the small scope check yourself and say no independent design gate was needed. Use [scope-review.md](references/scope-review.md). Repair concrete in-scope omissions; do not loop over stylistic preferences.
7. **Present and stop.** Return one current plan, not a collection of worker reports. Make unresolved decisions visible. The user may discuss or revise it without another command. The user may comment or explicitly decide open product choices. This read-only skill must **never** implement or publish; a later explicit `$deliver-pr` authorizes the bounded task without requiring plan approval.

## Boundaries

No product-code edits, persistent test changes, commits, pushes, PRs, production access changes, or external writes. Local reproduction may create disposable fixtures and artifacts only in an authorized sandbox; it is not permission to mutate production, shared staging data, or the deliverable worktree. Never change installed skills, agent configuration, or permissions to make a task pass.

If evidence is missing but useful work remains, continue the safe parts. Ask only the single material question that cannot be resolved from available sources. For a diagnosed non-code issue, recommend the appropriate action instead of inventing a patch. A runtime pause is not a design failure.

## Result

Lead with **PLAN READY**, **INVESTIGATION INCOMPLETE**, or **NO CHANGE NEEDED**. Then provide the diagnosis/current behavior, proposed change, non-goals, acceptance checks, and material open decisions, proportional to the task. Cite concrete evidence. Keep raw logs and worker chatter out of the user response. No invented approval IDs, hashes, or elaborate approval forms.
