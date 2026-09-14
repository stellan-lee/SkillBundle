# Workflow contract

## Choose the smallest route
- **Create:** inspect inputs -> lock brief -> design page jobs -> produce shared data/UI/chart assets -> assemble -> render -> audit -> bounded repair -> deliver.
- **Revise:** inventory original -> define change set and dependencies -> patch only affected assets/slides -> re-render -> compare unchanged slides -> audit affected slides -> deliver a new version.
- **Review:** no source edits; render/read/audit and report.
- **Tiny edit:** a known local text/label change does not need a new storyline, a UI prototype or financial model. Record request, source hash, affected slides and validation in `change.json`; run the applicable checks only.

## 0. Capability preflight
Read tooling guide and run `scripts/doctor.py` from the project. Identify available input readers, PPT authoring, image viewing, browser and renderer. Do not install globally or send private material to an external conversion service. Ask before any required network/package installation not already authorized by the user's environment.
Rendering unavailable -> proceed with verifiable tasks but final status remains visually unverified/draft. Numerical material missing -> follow locked numerical mode, not an invented scenario.

## 1. Inspect and lock
Create a project-local job with `scripts/new_job.py` if helpful. Read relevant source files and rendered images, classify their roles, and preserve source hashes.
Populate `brief.json`. Required: audience, audience decision, purpose, language, mode, deliverables, content boundaries, constraints, data policy, reference role, and acceptance criteria version.
Ask ONE consolidated set of genuinely blocking business questions. Autonomous layout choices do not need approval. User request to plan only means stop after planning; otherwise no routine stop between phases.
Never silently relax a hard requirement. Approval freezes a known decision, not the right to ignore later user changes; later changes update brief version and affected checks.

## 2. Plan page jobs and choose a visual direction
Create `slides.json` with stable IDs, audience question, one takeaway, dominant visual, source/data references, on-screen copy, notes, disclosure and editability.
For a substantive deck, internally compare 2 short visual/story directions; choose one against the accepted profile. Do not force all decks to use 15 slides or the sample palette.
Sketch one representative product page and one quantitative/evidence page before replicating a whole deck. Self-check them against the rubric. Ask the user only when brand or product scope cannot be resolved.
No opening sequence of generic market background unless it materially serves the audience decision.

## 3. Build reusable evidence
Data owner produces one shared dataset. UI owner implements only scoped local demo states. Claim analyst returns fact/target/assumption/proposal distinctions.
Every asset gets a path, source/provenance, status, and page dependents in the slide plan. Material source facts must be locatable by file/page/URL.
No real external side effects from prototype controls.

## 4. Assemble the deck
Main agent is the only owner of final deck generation. Specialists return assets, never independent slide themes.
Use native editable title/text/labels and deterministic charts. Product screenshots carry consistent UI tokens and data.
Keep presentation copy separate from speaker notes, source details and internal TODOs. Essential capability or data limitations must not be hidden only in notes.
No invisible full-size objects or extra charts left behind from prior slide versions.

## 5. Validate final bytes
Run data tests, source/terminology audit, PPT structural checks and full rendering.
Open the actual rendered images of every main slide. For edits inspect every changed slide plus full-deck montage and unaffected-page diffs. Read notes separately; notes do not prove visible labels are correct.
Obtain fresh independent visual review for substantive work where supported. Reviewer sees brief, applicable profile/examples, final render manifest, final hash, and relevant sources.
Track observations in one issue ledger with stable IDs. Reject review requests that contradict frozen requirements or merely change taste.

## 6. Repair and stop
Maximum 2 repair rounds. Fix blockers/majors, then check affected dependencies. Minor issues may remain with explicit acceptance.
User requirements change -> record new scope, not another unexplained repair loop.
No renderer, unreadable source or unresolved blocker -> deliver clearly scoped draft or blocked report. Do not mark ready by editing the review status alone.
Use `check_job.py gate` for report/hash integrity; it cannot prove an agent truly viewed images.

## 7. Deliver
Provide requested files and a short handoff: scope done, actual tests, render engine, model/prototype status, numerical mode, editability, and unresolved material limits.
Do not claim source/financial validation from visual beauty. Do not re-open accepted topics unrelated to this revision.
