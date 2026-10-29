---
name: deliver-pr
description: "Deliver a bounded engineering task through read-only Understand, implementation, validation, independent review and a Draft PR. Stop before writes when requirements are unclear. Preserve delivery intent through Chat clarification; no Design Doc or design approval. Never merge or deploy."
---

# Deliver PR

Own the task in the **existing parent thread**. An explicit delivery request, including `$deliver-pr`, authorizes normal in-scope implementation and Draft PR creation only after Understand passes and subject to repository/tool permissions. Never invoke implicitly from discussion-only intent. **No separate `$investigate`, design approval, or shipping command is required.**

## Bootstrap

Read [understand.md](references/understand.md) for the shared entry gate, [dispatch.md](references/dispatch.md) for native role selection, and [resume.md](references/resume.md) for intent/candidate continuity. Keep the parent as sole coordinator; load delivery methods only when their phase begins.

## 1. Understand — read-only

1. **Bind intent.** Distinguish DELIVER from DISCUSS using the user's original request and explicit later changes. Clarification does not reset delivery intent. A clear discussion remains discussion; "do not implement yet" overrides prior delivery intent.
2. **Inspect the repository.** Read governing instructions, current Git state, relevant implementation, interfaces/configuration and tests. Preserve unrelated work. If essential repository evidence is unavailable, STOP rather than guessing. Skip repository inspection only when the task has no existing repository.
3. **Establish clarity.** Resolve Goal, Expected Behavior, Scope and Acceptance Criteria from the conversation and verified evidence. Do not demand a template or decide missing product behavior through defaults. Technical implementation details are not user-owned requirement blockers.
4. **Escalate only genuine exceptions.** If a material requirement, product decision, target or authority is unresolved, STOP the delivery flow and ask the smallest necessary question in Chat. No edits, prototypes, fixtures, write-capable workers or independent implementation slices before the gate passes. Read-only exploration may continue to answer the blocker.
5. **Route once clear.** Clear + DELIVER enters Deliver automatically, including after clarification, without another command or approval. Clear + DISCUSS stays in Chat until the user explicitly requests delivery. No Design Doc, approved plan, or design-review stage is required.

## 2. Deliver — implement, test, verify, PR

1. **Implement the understood outcome.** Choose the smallest maintainable engineering approach; reuse established owners/interfaces. Usually assign one `implementer` with owned paths, clear behavior and acceptance checks. Optional specialist analysis is a tool, not a mandatory design gate. Follow [implementation.md](references/implementation.md).
2. **Stop on new ambiguity.** If a previously unseen material product conflict or acceptance ambiguity appears, stop all task mutations, preserve partial/user work, and return to Understand. Do not work around the blocker by inventing behavior or continuing other slices. Resume automatically only when the gate passes and delivery intent remains.
3. **Validate.** Freeze the candidate; run focused and repository-required checks and relevant behavior/contract validation. Record PASS / FAIL / BLOCKED / NOT RUN honestly. Follow [validation.md](references/validation.md).
4. **Independently review and correct.** Require a fresh `code_reviewer` or selected `_deep` variant on the complete candidate and original requirements. Fix supported in-scope MUST_FIX findings, rerun affected checks, and renew review. Repeated non-progress calls for a new hypothesis or checkpoint, not identical retries. Follow [review.md](references/review.md).
5. **Ship the Draft PR automatically.** After essential local validation and independent current-candidate PASS, stage exact intended changes, commit, push, and create/update the task Draft PR without extra approval. Inspect current CI, fix code-related failures where possible, and disclose pending/blocked checks. Follow [shipping.md](references/shipping.md).
6. **Report or checkpoint.** Summarize behavior delivered, PR, actual checks/review and limitations. Preserve a concise resume point when interrupted; do not ask for unchanged design approval. Follow [resume.md](references/resume.md).

## Hard boundaries

Never merge, enable auto-merge, mark ready, deploy, release, tag, force-push, rebase, amend, reset, clean, remove unrelated work, alter CI requirements or weaken tests. Do not modify production/shared records, privileges or security controls based only on delivery intent. Respect stricter repository instructions, provider permissions and platform confirmation prompts.

Default to one task and one authorized repository. Reading another repository does not authorize writing it; multiple Draft PRs require explicit multi-repository scope. Do not expand a small task into a redesign or turn an advisory into a requirement. Understand is read-only even when the user has already asked for delivery.

## Terminal result

- **COMPLETED**: in-scope outcome delivered, essential local checks passed, complete candidate independently reviewed and Draft PR created/updated. Pending CI is stated, not called green.
- **NO CHANGES REQUIRED**: verified behavior already exists; do not open an empty PR.
- **HUMAN INPUT REQUIRED**: unresolved requirement/intent, product/risk decision, authority or inseparable user-work conflict; delivery is stopped.
- **BLOCKED**: essential evidence, verification or review unavailable, or unresolved MUST_FIX prevents safe publication.
- **PAUSED**: runtime interruption with a recoverable checkpoint.

If a Draft PR already exists and a later required gate fails, leave it Draft and disclose the incomplete state. Never claim unverified work is completed.
