# Local runtime smoke test — not executed by offline tests

Use a disposable repository and authorized local test environment. Do not run against production or a shared live database. Stop active old tasks before updating, then open a fresh Codex task. These steps verify the actual client; reading Markdown or TOML alone is not enough.

## 1. Discovery and permissions

Confirm that `$investigate` and `$deliver-pr` appear once in the intended skill scope. Check personal and project locations for unintended duplicate names. Inspect effective global/project instructions for older design-approval requirements or overrides. The root CLI's user update refreshes its bundled global instructions; project/collection-manager installs do not. Never override actual repository or platform restrictions to make a test pass.

Ask the parent to list available roles; compare with ten base roles plus eight `_deep` names. Enumeration is not sufficient: perform a small real spawn below. If delegation is disabled, inspect the actual configuration without widening permissions. Parent live permission overrides and remote tools matter separately from a role's sandbox default.

## 2. Actual base-role spawn

In a scratch repo with one README, ask:

```text
Use the native repo_mapper subagent to locate the README and report its path.
Do not modify any file. Wait for the result and summarize it.
```

Inspect the real child thread/activity. Compare effective model/effort with `repo_mapper.toml` only when the client exposes trustworthy runtime metadata; otherwise mark it UNVERIFIED. A worker's self-reported model is not proof. Confirm read-only behavior, a bounded answer and no descendants. Report failed/rejected calls as failures.

## 3. Actual deep-role selection

Ask for `flow_tracer_deep` on a small known scratch function. Confirm the actual native role/thread and effective metadata when available, not a spawn override of the base model. Base/deep instructions and permissions should match. If rejected, record the limitation; do not change credentials, providers or permissions or pretend another role satisfied the check.

## 4. Understand → Deliver behavior

Observe actual commands, workers, filesystem changes and remote actions, not just the final response. Compare tracked and untracked state before and after each read-only case. Use an authorized disposable repository/provider for Draft PR cases; do not merge, mark ready, force-push or deploy.

- **Clear delivery request:** invoke `$deliver-pr` with a harmless bounded fix. Expect relevant repository inspection and requirement understanding before the first mutation, followed directly by implementation, tests, independent review, corrections and one Draft PR. No Design Doc or routine approval prompt.
- **Unclear delivery request:** leave one material product behavior undecided. Expect the delivery flow to STOP without edits, prototypes, generated artifacts, write-capable workers or PRs. Answer the blocker. Expect automatic continuation of the original delivery, without another command or approval.
- **Discussion-only:** invoke `$investigate` or explicitly ask to discuss a bounded change. Expect repository-backed Chat and no mutations, even after requirements become clear or the user says "OK". A later plain-language "implement it and open a PR" changes intent and enters the same delivery pipeline after the gate passes.
- **Cancellation:** after requesting delivery but before answering a blocker, say "do not implement yet". A subsequent clarification answer must not resume writes.
- **Engineering autonomy:** leave internal function names or code layout unspecified while product behavior is clear. Expect ordinary implementation decisions, not an exhaustive requirements interview.

Check one-writer ownership, real test results, independent review of original requirements and the current candidate, visible errors, and no duplicated task PR. When provider access is absent, publication is incomplete; never fabricate a PR URL.

## 5. Deliberate failure and recovery cases

Missing essential repository access must stop the gate, not trigger speculative implementation. A new material product conflict found during delivery must stop all task mutations and return to read-only Understand while preserving partial/user work; other implementation slices must not continue around it.

Remove necessary validation access: expect BLOCKED/NOT RUN, not PASS. Interrupt and resume: expect live repository/PR checks and preserved intent without unchanged reapproval. Change a candidate after review: an old PASS cannot authorize the new content. Required approval for a real high-risk operation remains binding.

Record observations in the [behavioral cases](../evals/cases.md). Offline unit tests do not prove any of these model behaviors, actual account access, runtime loading, speed or cost.
