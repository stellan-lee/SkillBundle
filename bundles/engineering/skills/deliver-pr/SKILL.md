---
name: deliver-pr
description: "Explicitly deliver the current bounded engineering task end-to-end, from investigation and minimal in-scope design through implementation, validation, independent review, corrections and one Draft PR per authorized repository. Escalate only unresolved product decisions or authority boundaries. Never merge or deploy."
---

# Deliver PR

Own the task in the **existing parent thread**. Explicitly invoking `$deliver-pr` for an identifiable bounded task authorizes normal in-scope code changes and Draft PR creation, subject to actual tool permissions and repository rules. **No separate `$investigate`, design approval, or shipping command is required.** Never invoke implicitly.

## Bootstrap

Read [dispatch.md](references/dispatch.md) for native role selection and [resume.md](references/resume.md) for task/candidate identity. Load other references at the relevant phase. Keep the parent as sole coordinator and give workers bounded assignments.

## Procedure

1. **Bind task authority.** Resolve Why/What, acceptance behavior, non-goals, repositories, and existing constraints from the user's explicit request and verified context. Earlier plans are evidence, not authorization for added features. If the task or target repo is ambiguous, ask one narrow question before editing. Do not demand approval artifacts, timestamps, plan hashes or an additional `Approved`.
2. **Investigate.** Trace only necessary code paths, relevant docs, tests, and runtime evidence; inspect Git state and preserve unrelated changes. Use native mapping/tracing/contract/verification roles only for genuine evidence gaps. Do not require a separate invocation of `$investigate`.
3. **Choose the minimal in-scope design.** Prefer existing interfaces, owners and patterns. Define a concise internal plan with boundaries, invariants, non-goals and acceptance checks; no ceremonial design document or human design gate by default. For material design, have a fresh `scope_guard` challenge unsupported expansion, assumptions and unnecessary complexity; correct supported findings without interrupting the user.
4. **Escalate only genuine exceptions.** Pause affected work if the answer requires a new product/business behavior, acceptance trade-off, data-retention/compatibility policy or risk choice not settled by the task; or needs new repository write scope, authority, credentials, live/shared data, security changes, destructive operations, or a platform-required approval. Provide evidence, a recommendation and the smallest decision question. Technical choices within the accepted What remain yours. Continue independent safe work; silence is never consent.
5. **Implement.** Usually assign one `implementer` with explicit owned paths, task-authorized behavior, original constraints and acceptance checks. Add proportional tests, preserve contracts and avoid incidental refactors. Follow [implementation.md](references/implementation.md).
6. **Validate.** Freeze the current candidate and run focused and repository-required tests, practical behavior checks and affected contract validation. Classify PASS / FAIL / BLOCKED / NOT RUN honestly. Follow [validation.md](references/validation.md).
7. **Independently review and correct.** Require a fresh `code_reviewer` or selected `_deep` variant on the complete current candidate and original task. Correct evidence-backed MUST_FIX findings within scope, then repeat affected tests and review. No reviewer-requested product changes without a real decision. On repeated non-progress, change the hypothesis or checkpoint instead of looping indefinitely. Follow [review.md](references/review.md).
8. **Ship the Draft PR automatically.** After essential local validation and independent current-candidate PASS, stage exact intended changes, commit, push, and create/update the task Draft PR without additional approval. Inspect current CI, fix code-related failures when possible, and disclose pending/blocked checks. Follow [shipping.md](references/shipping.md).
9. **Report or checkpoint.** Summarize delivered behavior, Draft PR, checks, independent review and limitations. On interruption, preserve a precise resume point, not another unchanged approval request. Follow [resume.md](references/resume.md).

## Hard boundaries

Never merge, enable auto-merge, mark ready, deploy, release, tag, force-push, rebase, amend, reset, clean, remove unrelated work, alter CI requirements or weaken tests. Do not modify production/shared records, privileges or security controls based only on task-level authorization. Respect stricter repository instructions, provider permissions and platform confirmation prompts; this skill does not override them.

Default to one task and one authorized repository. Reading another repository does not authorize writing it; multiple Draft PRs require explicit multi-repository scope. Do not expand a small task into a redesign, or turn an advisory into a requirement.

## Terminal result

- **COMPLETED**: in-scope outcome delivered, essential local checks passed, complete candidate independently reviewed and Draft PR created/updated. Pending CI is stated, not called green.
- **NO CHANGES REQUIRED**: verified behavior already exists; do not open an empty PR.
- **HUMAN INPUT REQUIRED**: precise missing product/risk decision, authority/permission, or inseparable user-work conflict.
- **BLOCKED**: required verification/review unavailable or unresolved MUST_FIX prevents safe publication.
- **PAUSED**: runtime interruption with a recoverable checkpoint.

If a Draft PR already exists and a later required gate fails, leave it Draft and disclose the incomplete state. Never claim completed work that is unverified.
