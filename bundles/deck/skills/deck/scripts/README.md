# Helper scripts: optional local building blocks

Not an orchestrator. The parent agent reads the relevant recipe and invokes only the scripts needed. Paths below assume `S` is the absolute installed `deck` skill directory and the current directory is the user's project. Shell examples are for macOS/Linux. Python 3.11+; see `requirements.txt` for optional file/render/validation packages.

## Preflight and initialize
```bash
python3 "$S/scripts/doctor.py" --json
python3 "$S/scripts/new_job.py" .deck/proposal --mode create --input ./inputs/onepager.md
```

`doctor.py` reports local tools without installing anything. `new_job.py` creates templates in a fresh job directory, records original input paths and hashes, and refuses existing job paths. Fill the brief/slide plan before authoring. The `__NEEDS_INPUT__` markers intentionally fail validation at delivery.

## Inspect a source PPTX
```bash
python3 "$S/scripts/inspect_pptx.py" ./inputs/original.pptx --out .deck/proposal/source-inventory.json
```

Reads zipped XML without executing embedded content or using OCR. Returns native slide IDs, physical order, printed-label candidates, shapes, text, notes, media hashes, and external links. Printed labels and geometry are heuristics, not definitive visible page numbers/overlap checks. Inspect the actual rendered slides for visual and grouped-object decisions. A slide notes source reference is not automatically a verified claim.

## Render final PPTX (or PDF) and create evidence
```bash
python3 "$S/scripts/render_deck.py" .deck/proposal/output/deck.pptx --out .deck/proposal/renders/final
```

Requires LibreOffice for PPTX plus PyMuPDF/Pillow. The output directory must be new; old renders cannot masquerade as the current final artifact. Outputs `deck.pdf`, page PNGs, `montage.jpg`, `render.json` with artifact/render hashes. An isolated temporary LibreOffice profile avoids sharing an interactive office session. PPTX hidden slides / unsupported features need manual coverage checks; PDF page counts must agree with the planned delivered pages.

Inspect PNGs full-size and montage after rendering. Saving a PPTX or rendering it is not a visual review. Package only final user outputs, not internal debug materials or fonts.

## Minimal text patch for suitable existing files
```bash
python3 "$S/scripts/patch_text.py" ./inputs/original.pptx .deck/proposal/output/revised.pptx \
  --slide-id 257 --shape-id 4 --old 'Old title' --new 'New title' \
  --report .deck/proposal/patch.json
```

This deliberately narrow tool edits an exact single XML text run, scoped by native slide ID and shape ID. It refuses the original path and existing output files, missing/multiple matches, and cross-run text. Resolve IDs with `inspect_pptx.py`. It is not a universal editor; for split-run or design changes use a deliberate different method and render the result. Other ZIP entries' uncompressed bytes stay unchanged.

## Revision regression
```bash
python3 "$S/scripts/compare_renders.py" .deck/proposal/renders/before/render.json \
  .deck/proposal/renders/final/render.json --allowed-pages 4,5 \
  --out .deck/proposal/regression.json
```

By default pages match by order. For insertions/deletions/reorders pass `--map mapping.json`, a complete list of `{before, after, allowed}` (1-based indices; null for insertion/deletion). It must cover every before/after page exactly once. The tool requires identical renderer metadata. Threshold differences are normalized RGB means, not proof of semantic equality; any changed intended slide still needs visual inspection. Output is bound to both manifests.

## Cash math (only when relevant)
```bash
python3 "$S/scripts/cash_model.py" .deck/proposal/data/cash-input.json \
  --out .deck/proposal/data/cash-output.json
```

Rows cover each consecutive month, including month0; values are explicit cash outflows for current/retained/added, two-decimal precision. Numbers in `examples/cash-input.example.json` are **test-only TEST_UNITS**, not customer assumptions or quotes. The model computes proposed=retained+added, savings=current-retained, net=savings-added, cash ROI, first and sustained recovery at monthly boundaries. It rejects missing values, negative outflows, nonfinite amounts and illustrative mode. It is an undiscounted comparator, not a general revenue, tax, financing or IRR model.

For illustrative diagrams, use the rules in `references/data-and-finance.md`; do not pass nonexistent financial inputs as zeros or reuse a crossing date from a decorative picture.

## Schema checks and final gate
```bash
python3 "$S/scripts/check_job.py" validate .deck/proposal/brief.json --schema brief
python3 "$S/scripts/check_job.py" gate --job .deck/proposal --out .deck/proposal/gate.json
```

The parent saves an **actually obtained** independent review as `review.json`, records the real invocation ID, and completes `delivery.json`; a returned JSON object is not permission to invent a review. Review binds the brief, artifact and render manifest hashes and criteria version. The gate checks final-byte freshness, requested outputs, required page review coverage, unresolved issues, cash calculation consistency and revision regression. It does not judge image quality or prove that a reviewer truly acted; the workflow must execute those steps.

Quantified scenario/verified cash work requires `cash_input`, `cash_output` in delivery and a passed data audit. Revise requires `change.json` and a regression report tied to the final render. `review` mode is for reporting, not artifact creation; use the dedicated review skill and report its limits honestly rather than manufacturing a deck-delivery gate.
