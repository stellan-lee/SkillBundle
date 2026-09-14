# Optional local UI scaffold

This is a small **deterministic, runnable prototype**, not a real AI integration and not the original customer's application. It has no DMALL logo, no network API, no telemetry, and no real messaging. It deliberately uses the session's clearly simulated event examples to illustrate result-first design.

Copy this entire directory into your job before modifying. `fixture.js` is the single event-data source; `app.js` computes means/distribution and renders overview, time analysis, before/after and editable summary. It rejects inconsistent A-event totals. Retarget data, labels, task and styles for the new brief instead of reusing cold-chain assumptions blindly.

```bash
node serve.cjs 5173
# Open http://127.0.0.1:5173

# Only after approving a job-local Playwright install and browser availability:
node capture.cjs /absolute/path/to/job/ui-captures
```

`capture.cjs` runs actual buttons, opens evidence, edits and copies summary, then captures four 2560×1440 images. It does not download a browser automatically. `DECK_CHROMIUM=/path/to/chromium` can select an already installed browser.
Rendered stills are evidence of the tested local mock only, not product/backend/model readiness.
The component is a starting pattern, not a requirement to build UI for every deck. A finance-only revision should not load it.

## Restricted browser environments
If local navigation is blocked by managed browser policy, do not disable that policy. The optional bundle test `tests/ui_offline.cjs` can exercise the DOM with local file contents and explicitly reports that HTTP capture and successful Clipboard were not tested. On a normal authorized local environment, use `capture.cjs` and inspect its output. Its successful run is still only a fixed-data prototype test, not a live-model evaluation.
