# Acceptance gates — fixed before production

## Readiness is purpose-specific
A customer-introduction deck can pass with clearly identified prototypes/illustrative economics. A budget-approval deck requiring quantified economics cannot. Static screenshots do not prove live UI or model behavior.
Default no unresolved blockers or majors; minors are optional, not reasons for endless redesign.
Freeze `criteria_version` in brief. Reviewers may discover violations of those criteria, not change the target style each round.

## Severity
- blocker: wrong scope/audience, fabricated material fact or forecast, broken file, missing required deliverable, source corruption, unsafe/private disclosure, mathematically wrong decision result.
- major: unreadable core visual, contradictory label/copy, missing requested comparison, incoherent UI action/result, unsupported maturity claim, unintended changes to locked pages.
- minor: polishing without material comprehension/correctness impact.
- preference: alternative aesthetic; do not treat as required unless brief says so.

## Mandatory dimensions when applicable
1. **Scope/claims:** sources support the claim with same units/conditions; mock/target/case/forecast status visible where needed; no legacy scope bleed.
2. **Audience/story:** each page answers a specific question, demonstrates a result, and fits audience decision. No copied One Pager paragraphs masquerading as design.
3. **Product:** visible question, meaningful result/action/evidence, tested status claimed accurately; no document-like duplication; tiny screenshot failure checked in slide render.
4. **Visual:** clear hierarchy, readable projected key content, no clipping/overlap, consistent relevant style, real image viewing at full scale and overview. Pixel heuristics alone cannot pass this dimension.
5. **Data:** deterministic values consistent across UI/prose/charts; financial mode honored; no artificial crossing, no data missing=0.
6. **Revision:** right printed/physical page, original untouched, unrelated slides unchanged or approved dependency explanation.
7. **Delivery:** requested files exist, final renderer output matches PPTX hash, actual editability explained, sources and prototypes not overclaimed.

## Review workflow
Review actual final bytes/images after all edits. Mandatory independent visual reviewer for substantive work when available; all changed slides full-size and whole montage. Source/data specialists audit material evidence and model changes.
Reviewer returns issue IDs, page/slide IDs, location, observed evidence and minimal action. No minimum issue count; pass with zero findings is allowed.
A read-only reviewer returns JSON; parent saves it verbatim with invocation/thread ID where available. Parent cannot silently rewrite a failed verdict to pass.
Review cannot cryptographically prove an image was viewed; label it an agent report, not a certified audit.
When independent agent or image view is unavailable: self-review is allowed but must be disclosed; gate defaults to draft unless brief explicitly permits self-review.

## Stop
Maximum 2 repair rounds. Subsequent review checks repaired issues and regressions. New requirements cause a brief revision, not silent scope creep.
`check_job.py gate` checks schemas, file hashes, render completeness, reviewed page coverage and unresolved issues. It does not inspect pixels semantically or establish source truth.
Optional tools missing = skipped check with consequence, never false PASS. Keep a brief handoff instead of exporting internal error logs into client slides.
