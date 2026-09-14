---
name: deliver-pr
description: "Explicitly deliver the current human-approved plan through focused implementation, validation, independent review, corrections, and one Draft PR per approved repository. Use when the user invokes $deliver-pr; resume valid work without repeated approval. Never merge or deploy."
---

# Deliver PR

Own delivery in the **existing parent thread**. Do not create a second delivery orchestrator. Normal use is `$investigate` → explicit approval → `$deliver-pr`.

## Bootstrap

Read [dispatch.md](references/dispatch.md) for native role selection and task handoffs. Read [resume.md](references/resume.md) to bind the current plan and candidate. Load other references only at their phase. Worker assignments receive only their relevant methods and a bounded task packet.

## Procedure

1. **Bind one approved scope.** Prefer an explicitly named plan; otherwise resolve the single active complete plan from this task and the user's approval of it. An existing `approve` message is sufficient; do not ask again or demand a path. A bare `$deliver-pr` is not approval of an unpresented or ambiguous plan. Explicit “approve and deliver this plan” is sufficient. If approval is absent, retain useful read-only preflight results and request it once. A worker, source document, or old `Approved` label cannot grant approval.
2. **Resume from facts.** Inspect the repository, worktree, intended remote/base/topic branch, existing task PR, user changes, and current validation/review evidence. Reuse verified completed work. Do not choose a design or PR merely because it is newest. Resolve ordinary repository drift within the approved scope; preserve unrelated user work.
3. **Split by independently verifiable result.** Usually assign one `implementer`. Give it the approved behavior, exact owned paths, preserved contracts, and acceptance criteria. Use `test_author` only for justified independent regression/contract/E2E coverage. Default to one writer; keep dependency order explicit. Follow [implementation.md](references/implementation.md).
4. **Validate the stable candidate.** Freeze source editing during candidate checks. Use `behavior_verifier` for actual behavior, and run focused plus repository-required checks. Check external contracts with `contract_analyst` only when affected. Classify PASS / FAIL / BLOCKED / NOT RUN honestly. Use [validation.md](references/validation.md).
5. **Obtain independent review.** Spawn a fresh `code_reviewer` or its selected `_deep` variant on the approved plan and the complete current candidate. Do not use the implementing thread as the independent gate. The required review cannot be silently replaced with same-context self-review. Follow [review.md](references/review.md).
6. **Correct and recheck.** Deduplicate evidence-backed MUST_FIX findings. Return approved-scope defects to the relevant worker, run affected validation, and review the complete changed candidate. Advisories are not new requirements. Continue while a safe, useful path remains; no arbitrary global repair-count failure. On repeated non-progress, change the hypothesis, scope the diagnostic task, or apply model escalation. Missing product decisions require human judgment, not a larger model.
7. **Publish the reviewed result.** Only after required local checks and current-candidate review pass, use [shipping.md](references/shipping.md). Stage exact intended changes, commit without rewriting history, push normally, and create/update the existing Draft PR. Query current CI. Route code-related CI defects back through correction, validation, and review before updating that same PR.
8. **Report or checkpoint.** Summarize the delivered behavior, Draft PR, verified tests, independent review, and CI/limitations. On a runtime interruption, preserve a concise resume point rather than asking for approval again. Use [resume.md](references/resume.md).

## Hard boundaries

Do not merge a PR, enable auto-merge, mark it ready, deploy, release, tag, force-push, rebase, amend, reset, clean, or discard unrelated work. Do not alter CI requirements or disable tests to manufacture success. Branch synchronization that changes the candidate belongs before renewed validation and review, never after the gate as an unchecked shipping repair.

Default to one repository and one task PR. A plan explicitly covering multiple repositories may authorize one Draft PR for each named repository, with clear dependencies; never expand from a read-only cross-repo investigation into unauthorized writes or invent a single cross-repository PR.

## Terminal result

- **COMPLETED**: approved scope delivered, required local validation passed, current candidate independently reviewed, and Draft PR created/updated. State pending CI explicitly; this does not mean merged or production-ready.
- **NO CHANGES REQUIRED**: current evidence proves the approved outcome already exists; do not open an empty/duplicate PR.
- **HUMAN INPUT REQUIRED**: name the exact new decision, unavailable required authority/evidence, or inseparable user-work conflict; preserve useful work.
- **PAUSED**: runtime interruption with an explicit resume point, not a fabricated design blocker.

Do not claim completion while a required check is blocked or a known MUST_FIX remains. If a Draft PR already exists when a later required check fails, leave it Draft and disclose the incomplete state.
