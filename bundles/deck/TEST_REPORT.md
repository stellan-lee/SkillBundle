# Test report — v1.0.0

Test date: **2026-09-14**. Tests ran in a Linux container. These are helper/component tests, not evidence that a real Codex run generated a production-quality customer deck.

## Results

| Area | Result | What was actually checked |
|---|---|---|
| Python regression suite | **39 tests passed** | Native agent TOML; template schemas; reference hashes; install/update/uninstall; ownership and symlink safeguards; custom model policy; exact-text PPTX patching; cash identities; no-recovery and invalid inputs; render-diff rules; stale-review gates. |
| Loopback static server | **6 assertions passed** | Root and fixture GET; non-allowlisted file and traversal rejection; POST rejected; server bound to `127.0.0.1`. |
| PPTX authoring + rendering | **Passed** | Built a 4-slide smoke deck containing Chinese native text and two native numeric charts. Converted with LibreOffice, rendered each page with PyMuPDF, inspected page images and montage. Native axis titles and UI layout issues found during checks were corrected. |
| Actual localized PPT edit | **Passed** | Replaced one title run in slide `pptx-256`, produced a new file, rendered before/after. Only slide1 changed; slides2–4 had zero pixel differences in this renderer. |
| Approved source inspection | **Passed** | The shipped inspector read the user-supplied 21-slide final reference deck; original source remained untouched. No source deck was copied into this ZIP. |
| UI component DOM/state test | **Passed with a restricted harness** | Opened local HTML/CSS/JS using browser `setContent`: overview, time drilldown, evidence open/close, before/after, summary editing, draft retention and clipboard-unavailable fallback. Five states captured and visually inspected. No horizontal or vertical overflow at 1280×720 in the checked viewport. |
| UI normal HTTP capture + successful Clipboard | **Not verified here** | Managed Chromium rejected localhost navigation with `ERR_BLOCKED_BY_ADMINISTRATOR`. The HTTP server itself passed Node fetch tests; offline UI test did not prove a successful secure-context Clipboard operation. No browser policy was disabled. |
| Native Codex discovery/delegation/model call | **Not run** | No `codex` executable in the build environment. Config syntax was checked against official docs and parsed locally, but local account model access, Codex permissions and actual agent spawning need a first run on the user's machine. |
| macOS / Windows / Microsoft PowerPoint | **Not run** | Code includes macOS LibreOffice path discovery, but only Linux execution and LibreOffice rendering were exercised. No PowerPoint renderer parity guarantee. |
| One-pager → completed deck quality evaluation | **Not run through Codex** | The bundle contains a rubric and ten replay/regression task descriptions. No first-pass success rate or time/token saving is claimed. |

## Environment used

- Python 3.13.5; python-pptx 1.0.2; lxml 6.1.1; Pillow 12.3.0; PyMuPDF 1.26.7; jsonschema 4.26.0.
- Node 22.16.0; PptxGenJS 4.0.0.
- LibreOffice 25.2.3.2; Chromium 144.0.7559.96.
- Browser automation used the environment's Python Playwright driver package (`playwright-core` 1.57.0-beta-1764944708000) through a temporary local module mapping. That driver is **not bundled**. The standard Node `playwright` install/capture path still needs validation in the user's normal environment.
- Native Chinese rendering used the system's installed Noto Sans CJK SC. **No font binary is included or redistributed.**

An attempted temporary npm download did not complete in the network-limited environment. It did not alter the user's project or global dependency setup; the available local driver was used for the limited UI checks described above.

## Reproduce local checks

From the extracted bundle root, with the dependencies available:

```bash
python3 -m unittest discover -s tests -v
node tests/server.cjs

# Normal UI test: needs Node playwright and a permitted local Chromium.
# A fresh output directory is required. Optional: DECK_CHROMIUM=/path/to/browser
node skills/deck/components/ui/capture.cjs /tmp/deck-ui-capture

# Alternative offline DOM test: does not test HTTP navigation or successful clipboard.
node tests/ui_offline.cjs /tmp/deck-ui-offline

python3 skills/deck/scripts/cash_model.py \
  skills/deck/examples/cash-input.example.json --out /tmp/deck-cash-test.json
node skills/deck/components/pptx/smoke.cjs \
  /tmp/deck-smoke.pptx /tmp/deck-cash-test.json
python3 skills/deck/scripts/render_deck.py \
  /tmp/deck-smoke.pptx --out /tmp/deck-smoke-render
```

Use a locally installed CJK-capable font through `DECK_FONT` when needed. Do not copy this environment's font files.

## What the gate cannot certify

`check_job.py` binds the brief, artifact and render hashes to a review record and checks expected reports. It cannot prove that an agent viewed a screenshot, that source statements are true, or that a sample prototype is a production application. Test review records are explicitly synthetic unit fixtures; none are presented as an actual independent agent review.

This version is a tested local toolkit and a set of operational instructions. It is not a certified automatic-PPT system and does not guarantee a one-shot aesthetic match.
