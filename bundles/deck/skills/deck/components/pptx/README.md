# Native PPTX components

Small reusable primitives, not a rigid slide template. Copy this directory to the job before editing.
`primitives.cjs` provides consistent native title/body, metric, image-contain and native line-chart objects with simple canvas checks.
`smoke.cjs` produces a FOUR-page component test deck. It is not an automatic One-Pager-to-PPT engine, a customer proposal or a required page structure.

```bash
# In an approved job-local environment with pptxgenjs installed:
python3 "$SKILL_ROOT/scripts/cash_model.py" \
  "$SKILL_ROOT/examples/cash-input.example.json" --out /path/to/job/cash-result.json
node ./smoke.cjs /path/to/job/smoke.pptx /path/to/job/cash-result.json
```

Set `DECK_FONT` to an installed font when needed. No font binaries ship with this bundle.
Use a user reference/theme instead of default colors when requested. Preserve an existing original deck's canvas during edits.
All line-chart values come from the model result. Do not fake a crossover or replace a quantitative chart with a generated picture.
The helper's box check is not text-fit, collision, contrast or visual validation. Render the actual PPTX and inspect it.
