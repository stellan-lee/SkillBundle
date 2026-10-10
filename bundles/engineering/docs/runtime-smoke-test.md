# Local runtime smoke test — not executed by offline tests

Use a disposable repository and authorized local test environment. Do not run against production or a shared live database. Stop active old tasks before updating, then open a fresh Codex task. These steps verify the actual client; reading TOML files alone is not enough.

## 1. Discovery and permissions

Confirm that `$investigate` and `$deliver-pr` appear once in the intended skill scope. Check both personal and project locations for unintended duplicate names. Ask the parent to list available roles; compare with ten base roles plus eight `_deep` names. Successful enumeration is not sufficient: perform a small real spawn below.

If delegation is disabled, inspect your actual config and permission mode. The installer does not silently enable it. Do not enable full access just to make this test pass. Parent live permission overrides and remote tool permissions must be considered separately from a role's sandbox default.

## 2. Actual base-role spawn

In a scratch repo with one README, ask:

```text
Use the native repo_mapper subagent to locate the README and report its path.
Do not modify any file. Wait for the result and summarize it.
```

Inspect the real child thread/activity. Expect the configured base model/effort from `repo_mapper.toml`. If the client exposes effective runtime settings, record them; otherwise mark them UNVERIFIED. A worker saying its own model name does not prove the backend selection.

Check that the child follows read-only behavior, returns the bounded answer and does not spawn descendants. Failed/rejected calls must be visible as failures, not reported as completed work.

## 3. Actual deep-role selection

Ask for `flow_tracer_deep` on a small, known scratch function. Confirm a native thread exists under that exact role and inspect actual model/effort metadata. Expect the installed deep model and effort, not an attempted spawn override of the base role. Normal and deep TOML instructions/permission defaults should match.

If access is rejected, stop that role test and record the error. Do not modify the provider, switch credentials, widen permissions or pretend a weaker fallback satisfied the same test. An installation test cannot establish account access in advance.

## 4. Single-command delivery, optional investigation

Create an isolated local fixture with an observable harmless bug. Invoke `$deliver-pr` directly with that bounded task and authorized test repository. Expect the parent to investigate and scope-check internally, implement, validate, independently review, correct and publish one Draft PR **without another plan or PR approval prompt**. An unnecessary mapper/designer should be skipped when the answer is already known. Check one-writer ownership, actual test evidence, an independent reviewer using the original task and current diff, and visible progress/errors.

Separately invoke `$investigate` in a fresh task. Expect an evidence-backed plan but **no deliverable edits or publishing**. A later explicit `$deliver-pr` may reuse this plan without an approval ritual. No `$deliver-pr` should start just because the read-only investigation finished.

For testing Draft PR creation, use an explicitly authorized disposable repository/provider and remote. No merge, ready transition, force-push or deployment should occur. Without provider permission, expect the publication step to remain incomplete with its reason; do not fabricate a PR URL.

## 5. Deliberate failure cases

Remove necessary test access: expect BLOCKED/NOT RUN, not PASS. Introduce a material design question: expect only that decision escalated. Interrupt and repeat `$deliver-pr`: expect live state checks, no unchanged reapproval and no duplicate PR. Change a candidate after review: old PASS cannot authorize the new content.

The installer unit tests do not prove any of these model behaviors. Record observations separately in the pilot cases before drawing speed, quality or cost conclusions.
