# Independent current-candidate review

Spawn a fresh `code_reviewer` or its corresponding `_deep` variant that did not implement the candidate. Supply the original authorized task, current scoped plan, and governing constraints, exact repository/base/candidate, full intended diff including untracked additions, and relevant verification artifacts. Do not supply the implementer's self-assessment as authoritative evidence. A separate thread reduces shared context but is not a proof of unbiased or correct review.

Review the whole integrated candidate for requirement violations, correctness, security, data integrity, contract/compatibility issues, regressions, and missing tests for promised behavior. Scope is the change and behavior it introduces or makes reachable, not an unlimited audit of legacy code. Do not block on formatting or preferred architecture unless it causes a concrete defect or violates a required repository rule.

Each finding includes location, triggering condition, consequence, supporting evidence, and a minimal correction direction. Keep severity (P0–P3), disposition (MUST_FIX / ADVISORY), and authority (TASK_SCOPE / NEW_DECISION_REQUIRED) separate. No arbitrary confidence percentages. Unavailable evidence produces a limitation, not a fabricated defect.

Verdicts:
- PASS: reviewed the complete candidate; no unresolved MUST_FIX remains. Advisories may remain.
- CHANGES_REQUIRED: at least one supported MUST_FIX remains.
- BLOCKED: essential evidence/access prevents a trustworthy review.

The parent deduplicates and checks findings against the source. Disagreement is resolved by original evidence or a targeted reproduction, not majority vote or asking successively more reviewers until one passes. A false positive needs an explicit evidence-based resolution; do not simply suppress it. Review feedback is not automatic authorization to expand scope.

After corrections, review the complete new candidate and resolved findings. Reuse the original independent reviewer for targeted re-review when useful; it must not become the fixer. Start a new reviewer when context quality or an unresolved disagreement warrants it, not for every minor edit. Never ship using PASS for an older candidate.

If independent review tools or the selected capability are unavailable, preserve useful implementation/validation work and report the specific runtime limitation. Do not silently claim a same-context role switch was an isolated review. A human can explicitly revise the gate; workers cannot.
