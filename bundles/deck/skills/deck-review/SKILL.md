---
name: deck-review
description: "Review an existing PPT/PPTX/PDF for audience fit, product presentation, scope, data integrity, readability, and regression. Read and render only; do not change the source deck. Use when asked to review slides, evaluate a version, or find problems without requesting edits."
---
# Deck Review
Resolve the sibling `../deck/` directory relative to this skill; call it `DECK_ROOT`.
Read its `references/quality-gates.md`, `references/revision.md`, and `profiles/product-first.md`.
Read `references/delegation.md` only for delegating independent review. Read `references/data-and-finance.md` only for numerical content.
If the sibling is missing, report an incomplete bundle installation rather than hallucinating its rules.

Read the requested file and any explicitly applicable accepted baseline. Inspect actual slide images, not just parsed text or notes.
Resolve displayed page numbers against physical slide indexes. A cover insert must not shift your interpretation silently.
Never overwrite, edit, rename or re-save the user's source file. Rendering into a separate workspace and producing a review report is permitted.
Freeze the review purpose and applicable criteria. Do not manufacture a requirement for ROI on every deck or require a live product for an explicitly declared mockup.

Delegate to `deck_visual_reviewer` for visual inspection and `deck_source_analyst` for source/claim audit when available and justified. Pass absolute reference paths and the target artifact hash. No recursive delegation. If unavailable, perform a clearly identified self-review, not a fabricated independent review.

Report by issue ID, exact page/slide ID, observed evidence, audience impact, severity, and minimal repair. Do not report a hypothetical defect as observed.
Prioritize blockers and major issues; mention minor style changes only if materially useful. Zero findings is a valid outcome.
Acknowledge what improved against a previous version without pretending static screenshots prove functioning interactions.

Use `templates/review.example.json` in the sibling skill for machine-readable output when useful. A review may be incomplete if rendering or source material is unavailable; explicitly identify unchecked dimensions.
Final answer: verdict for the stated purpose, the few most important actionable findings with source locations, and validation limitations. No unsolicited edits and no endless follow-up checklist.
