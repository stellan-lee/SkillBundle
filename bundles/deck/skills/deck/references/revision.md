# Revision contract

## Resolve the actual target
Inventory PPTX with `inspect_pptx.py`. Preserve physical index, native slide ID, printed page label if detected, title, shape ID and image hashes. Printed page "12" may be physical slide 13 after a cover. Resolve ambiguity from visible content first, ask only if it remains ambiguous.
Use stable semantic IDs in a generated job (`business.tco`, `product.weekly-review`), not only ordinal numbers. Native slide IDs help for existing files, but may change on wholesale regeneration.

## Define impact before editing
Write `change.json`: exact request, original path/hash, allowed slide IDs, dependent assets/copy, locked decisions and unchanged slides.
A global product rename affects cover, internal header, prototype label and close; it must NOT rewrite truthful legacy case names. A financial label update may affect legend, axis, copy and formula. Do not redesign unrelated pages.
Preserve approved graph shape ONLY for an explicitly illustrative cosmetic edit. Actual computed charts must follow actual data even when an old decorative reference crosses elsewhere.

## Edit safely
Never overwrite the original by default. Produce a new version. Do not edit by hidden deletion + full raster replacement when native editing is required.
`patch_text.py` handles an exact single text-run replacement in a known slide and optional shape. It refuses ambiguity and cross-run flattening; use an appropriate OOXML/native edit for other changes.
For complex PPTX, inventory charts, groups, fonts, diagrams, media, hidden slides and notes. Unknown objects require preservation and render validation, not blind re-authoring. Do not promise lossless editing by any generic library.
When code source exists, patch source + regenerate affected assets. When only a PPTX exists, use scoped native/OOXML changes or rebuild only authorized slides.

## Regression
Render original and result under same renderer/options. `compare_renders.py` requires identical dimensions/count by default and an explicit page-map for insert/reorder scenarios. Changes outside the approved impact set block a "targeted edit complete" claim until explained/repaired.
Visual difference is a detector, not a verdict of quality. A renderer or font change makes comparisons unreliable; record environment and rerender both.
Check slide text and images: changing outside labels does not fix stale text burned inside a screenshot. Hash/dependency tracking catches both.
Do not normalize/resave the entire deck only for a tiny spelling change when package-preserving XML patch is sufficient.
