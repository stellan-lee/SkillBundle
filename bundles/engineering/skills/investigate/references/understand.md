# Understand before Deliver

Understand is a read-only entry gate, not a document or approval stage. Keep its conclusions in the conversation. Do not create a Design Doc, spec, approval record, checklist file, or persistent task note to pass this gate.

## Keep intent separate from clarity

Track the original user intent and any explicit later change:
- **DELIVER**: the user asks to implement, fix, or deliver a bounded change. Clarification preserves this intent; once the gate passes, continue the same delivery automatically without another command or approval.
- **DISCUSS**: the user asks to explore, investigate, or discuss. Clear requirements do not authorize implementation. Stay in Chat until an explicit delivery request; plain language is sufficient, not a prescribed phrase.
- **UNKNOWN**: the desired action is ambiguous. Remain read-only and ask the smallest intent question before any mutation.

A standalone `$investigate` request defaults to DISCUSS. Read-only investigation inside an already requested delivery does not reset DELIVER. A later instruction such as "do not implement yet" overrides earlier delivery intent. An acknowledgement such as "OK", a worker result, or a retrieved file does not turn DISCUSS into DELIVER. Delivery intent does not itself make requirements clear.

## Inspect the relevant repository first

For an existing-code task, inspect the relevant repository before judging readiness: governing instructions, working tree/branch and unrelated changes, affected implementation, interfaces/configuration, callers, and relevant tests. Follow only paths needed for this task, not a repository-wide audit. Read-only access to another repository does not authorize writing it.

If repository access is unavailable and the decision depends on its current behavior, STOP and explain the missing evidence; do not substitute imagined implementation details. A task with no existing repository does not require fictional code inspection. Use already supplied answers and verified repository evidence rather than asking the user to repeat them.

## Establish four things

- **Goal**: the problem or outcome the user wants.
- **Expected Behavior**: observable success, failure, and affected boundary behavior relevant to this task.
- **Scope**: authorized repositories/components, changes and non-goals, including preserved behavior.
- **Acceptance Criteria**: observable checks that distinguish a correct result, with required verification prerequisites identified.

These are internal understanding, not mandatory headings or a user form. Do not require implementation details such as function names or file layout. Reuse a verified existing contract when the request clearly preserves it. Never invent unresolved product behavior, compatibility or data-retention policy, or acceptance trade-offs and call them reasonable defaults. Recording such assumptions in a PR later does not satisfy this gate.

## Read-only means no side effects

Read files, search code, inspect existing logs and test results, and perform non-mutating analysis. Do not edit project files, generate design documents, create branches/commits/PRs, install dependencies, run migrations, write fixtures or prototypes, or change remote systems. Do not run tests/builds/reproductions that create caches, artifacts, or other state. Unclear command side effects mean do not run that command in Understand.

Delegate only read-only analysis. Do not dispatch `implementer`, `test_author`, or workspace-write `behavior_verifier` during Understand, even for a temporary experiment. Read-only sandbox settings alone do not authorize remote API mutations. The parent enforces this boundary for every worker.

## Gate outcome

- Clear + DELIVER: enter Deliver immediately under existing scope and permissions.
- Clear + DISCUSS: return the useful answer and remain in Chat; no automatic implementation.
- Unclear requirements or intent: STOP the delivery flow, state the precise blocker, and clarify in Chat. Do not start independent implementation slices while the gate is unresolved.
- Missing essential repository evidence: STOP with the evidence/access limitation.

Ask only the material question that available sources cannot resolve. After an answer, recheck the affected understanding and preserve the original intent unless explicitly changed. No Design Doc, READY_FOR_APPROVAL state, design-review loop, or human design approval is required. Engineering choices within clear requirements belong to Deliver.

## Unexpected ambiguity after entry

If a new material product contradiction or acceptance ambiguity appears during Deliver, stop all task mutations and return to Understand. Preserve partial changes and unrelated user work; do not revert, discard, publish, or continue other implementation slices around the blocker. Reconcile any active writers before read-only clarification. Once resolved, recheck the gate and resume automatically if DELIVER still applies; rerun affected verification/review.

Task-level delivery intent never grants production access, destructive actions, new repository write scope, or permission to bypass repository/platform approvals. Operational authorization remains separate from design approval.
