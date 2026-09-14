# Product experience, not a document with a chat box

## Required evidence for product-first demos
Show a concrete user task, result, next action, inspectable evidence, and a usable output when relevant. Make the question-to-result relationship visible. These are not compulsory sequential steps for every real user.
Do not pretend dashboards, sorting, statistics or alerting are uniquely AI. Demonstrate reduction in the user's workflow and support for flexible questions.

## Design sequence
1. Preserve actual product capabilities, brand and accepted UI when supplied.
2. Choose one representative scoped task; use source data or an explicitly simulated dataset.
3. Build the smallest local prototype needed to demonstrate approved states.
4. Put results first; use a short conclusion and meaningful next actions. Detailed record/method sits behind evidence access.
5. Exercise navigation, evidence panels, comparison state and output copy/edit where claimed.
6. Capture at fixed viewport and deviceScaleFactor=2; increase pixels without shrinking the UI.
7. In PPT, show full context once, then crop/zoom interactions. Essential result/action must be readable at final slide size.

## Patterns
- Overview: visible current question, context filters, compact key results, comparative chart, next actions.
- Drilldown: selected entity preserved, new distribution/pattern, exact scope, evidence record link.
- Before/after: comparable periods and measurements, show unchanged metrics as well as improved ones, avoid causal certainty.
- Output: editable draft, evidence linked to specific statements, realistic copy/export state. Do not add a real send action by default.

## Reference session lessons
The cold-chain sample has A 8 events/240 minutes, C 7/70, D 1/180; missing E excluded. A before 14/420 and after 8/240 -> mean remains 30. These are simulated expression examples, NOT a default dataset for future clients, safety thresholds, verified product performance or evidence of an implemented model.
A screenshot is static. A deterministic click-through prototype is not live AI. A recorded demo is not an end-to-end product test.

## Technical design
Copy `components/ui/` into the job before editing. It is a generic optional scaffold, not a completed customer product. Never edit the installed component library for one job.
Use local fixture files and a single state model; all numbers in UI, slides and prose derive from data functions.
Use an evidence drawer or split panel anchored to the clicked statement. Avoid a tiny detached table that looks pasted into the slide.
No external login, messaging, ticket creation, telemetry, analytics or customer-data upload from a mock.

## Acceptance
Question/result relationship clear; buttons correspond to real prototype states; no duplicated full-table narration; stable context during drilldown; missing data visible; evidence locatable; critical UI readable in actual slide render.
Only claim interactions that were tested. If only stills are delivered, call them UI concepts/screenshots, not a functioning demo.
