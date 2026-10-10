# Native dispatch and handoff

Use the existing parent thread as the sole coordinator. The workflow owns task scope, decision escalation, integration, correction, publication, and recovery. A subagent owns one bounded result. Use native registered role names; no routing service, helper command, support directory, or model policy file is required at runtime.

## Select only the missing result

| Native role | Use for | Skip when |
| --- | --- | --- |
| `repo_mapper` | Locate relevant owners, entry points and tests | Locations already known |
| `docs_checker` | Verify one precise version-specific external fact | Current primary evidence is available |
| `flow_tracer` | Trace one actual execution/data/state path | A map answers the question |
| `contract_analyst` | Compare both sides of an affected boundary | No boundary uncertainty or change |
| `behavior_verifier` | Execute an authorized reproduction or acceptance check | Equivalent current evidence is valid |
| `designer` | Analyze one necessary material design decision | Parent can write a direct small plan |
| `scope_guard` | Independently challenge a material plan | Mechanical change with no design choice |
| `implementer` | Implement one approved behavior slice with unit tests | Outcome already implemented and verified |
| `test_author` | Write justified independent regression/contract/E2E tests | Routine implementer tests suffice |
| `code_reviewer` | Independently review the complete current candidate | An unchanged candidate already has valid independent PASS |

Do not launch all roles or split work by file count. Read-heavy independent assignments can run concurrently. A small change may need only parent planning, one implementer, and one independent reviewer, with validation run directly by the parent.

## Native model selection

Each native role TOML sets its own model and reasoning effort. Spawn the selected role using the actual tool schema, without redundant model/effort overrides. A fixed value in a role file overrides an explicit spawn value; a prompt asking that same role to use another model does not change this.

For materially difficult or high-risk work, select the corresponding `_deep` role instead of the normal role:

`flow_tracer_deep`, `contract_analyst_deep`, `behavior_verifier_deep`, `designer_deep`, `scope_guard_deep`, `implementer_deep`, `test_author_deep`, `code_reviewer_deep`.

These are native configurations for the SAME eight responsibilities, not eight extra workflow steps. They carry the same instructions and permissions. No deep mapper or docs checker is required: mapping and precise fact lookup remain narrow; assign hard interpretation to the relevant deep analyst. Recognize security/tenant isolation, data loss, concurrency/atomicity, migration/compatibility, and hard cross-service invariants before dispatch, not after cheap repeated attempts. A task may choose a deep role on its first attempt.

When improving an insufficient normal result, narrow the packet, retain evidence and attempts, and start the corresponding deep role. Do not run both to obtain competing votes. More reasoning does not grant missing approval, access, or product decisions. Never edit installed configurations, add providers, widen permissions, or silently downgrade a required high-risk/independent gate to make a run succeed. Model availability must be verified in the actual runtime. If a role is missing or rejected, report the concrete limitation; continue safe optional work without claiming the missing role ran.

Native registered identity and actual tool results govern the worker. A `_deep` suffix is not permission to redesign or expand scope. Record effective model/effort only if the client exposes trustworthy runtime metadata; otherwise mark it unverified. Self-reported model names are not verification. Model selection is an initial engineering policy, not a cost or speed guarantee.

## Small, complete task packet

Supply the following information in ordinary text; exact headings are not mandatory:

```text
Goal: One question or independently verifiable deliverable.
Scope: Relevant repositories/components and exact boundaries.
Inputs: Original requirements, task-authorized scoped plan when relevant, versions, evidence.
Write boundary: Owned paths OR explicit read-only scope; allowed test scratch locations.
Done when: Concrete completion condition.
Return: Result, source anchors, actual checks/changes, remaining gaps.
Methods: Only the necessary accessible reference paths or excerpts.
```

Workers already contain their stable contract in developer_instructions. Do not require a separate common-contract file. Resolve method paths relative to THIS skill's actual location before sending them; do not assume a worker shares your current directory or environment. Do not copy the entire noisy parent conversation. An independent reviewer gets the original task, current scoped plan, and actual integrated diff, not the implementer's self-approval. Do not request a full parent-context fork for an independent gate; use a clean bounded assignment if the runtime supports it, and disclose any unavoidable inherited context. Never invent unsupported spawn parameters or claim a file was accessible without checking.

## Coordination and visibility

As a bundle policy, use at most four concurrent workers, or a stricter user/runtime limit. This is an instruction, not an enforced scheduler; the optional native [agents] configuration can impose a thread cap. Close completed threads when safe. Do not let workers recursively delegate.

Default to **one writer per worktree**, including test authors. Verifiers may write only authorized test artifacts and fixtures, not source or tracked expectations. Freeze source/test editing while gates inspect the same candidate. Parallel writes require proven disjoint ownership or explicit isolated worktrees, safe integration and renewed final checks. Shared test resources must also be isolated. Do not let a parent write into a worker's owned files concurrently.

Give the user brief milestone/status updates with role, task and actual state when useful: running, completed, failed, waiting for input. Report tool failures rather than leaving invisible orphan work. A failed worker is a task-level event, not an automatic overall failure. Correct the input, supply missing evidence, or choose a safe new path. Never claim a workflow continues after the active run ends.

Native sandbox defaults and disabled child delegation assist boundaries; parent live permission overrides and non-filesystem tools still matter. Read-only roles must not mutate remote systems using MCP/browser/API tools. The parent remains responsible for authorization.

## Reconcile evidence without repeating work

Check load-bearing anchors, resolve contradictions with targeted follow-ups, and retain compact results. Do not repeat every worker's search or accept a unanimous but unsupported conclusion. Route defects to their owner; reviewers never become fixers. Finish when the workflow's acceptance conditions are met, not when every role has run.
