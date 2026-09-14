# Data, charts and business cases

## Lock the mode before drawing
`not_applicable`: do not introduce a financial section.
`illustrative`: explain a relationship only. Visible "illustrative / not a forecast". No monetary/date precision or implied guaranteed crossing. A curve is not a computation result. Keep axis meaning even if ticks are intentionally omitted.
`scenario`: calculate from explicitly authorized assumptions with input provenance, scope, units and sensitivity; label projected. A price invented only to force a crossing is not an acceptable assumption.
`verified`: known applicable inputs with supporting sources; future outcomes remain projections when applicable. Never convert a demo into realized ROI.
Missing inputs are NOT zero. Do not downgrade requested calculations to a picture without telling the user.

## Common chart rules
Use one dataset/model for charts, UI and copy. Define quantity, unit, aggregation, period, population and missing-data treatment. Linear x spacing must reflect elapsed time/quantity; categories are not a numeric time axis. Do not use smooth curve shape to imply an unsupported accelerating trend.
Cumulative cost's value at time T is total cost; area under an already cumulative curve is not TCO. An area is cost only under a cost-rate curve with consistent time units.
Keep original cash timing, staged rollouts, renewals, upkeep, retained staff costs, implementation and taxes explicit. Do not assume new technology has lower operating costs.
Deterministic charts should be native editable objects or program-generated vectors. Do not ask image generation to invent numeric plots or exact labels.

## Cash-basis TCO and payback used in this bundle
For the same scope/months/currency:
- `current`: cash outflow if continuing the current approach, from the evaluation date forward.
- `retained`: old cash outflow still required after adoption.
- `added`: gross project-added cash outflow (startup, hardware, implementation, services, incremental staffing, maintenance, authorized expansion).
- `proposed = retained + added`
- `savings = current - retained`
- `net = savings - added = current - proposed`
- `cash_ROI = net / added` only when cumulative added > 0.
All symbols above denote either consistently monthly or consistently cumulative quantities; never mix them.
Use `scripts/cash_model.py` to compute monthly/cumulative results and check this identity.

If both charts use exactly these cash flows, TCO equality and cash-payback equality are the SAME condition. Do not invent different crossover dates for two views of the same ledger. Adding benefit categories outside TCO requires a separately defined model, not silent mixing.
Do NOT call `(proposed TCO - current TCO)` gross new investment and add the same savings again.
No ROI denominator if zero/negative gross added cash outflow; report net flow and explain.
Payback may not occur in the horizon, or may reverse after a later investment. Report first crossing and whether recovery persists; do not guarantee permanence.

## Baseline and initial values
Forward-looking baseline usually starts at zero if no current-approach payment occurs at t=0. Existing sunk spending is excluded from switching comparison. Current renewals or replacements at t=0 are included if actually due in this option. New startup expenditure appears when paid; do not invent an initial amount or pay all staged rollout costs at month zero.
Both curves include retained relevant expenses. Cutting data-work hours does not automatically cut salary outflow.
Cash, valued staff capacity, expected risk reduction and nonfinancial service improvement are separate views. Do not count the same saving in both cost reduction and additional return. Energy differences are not verified energy savings. Food-temperature thresholds in simulations are not universal safety rules.

## Freeze and tests
Store input assumptions separately from derived outputs. Each number has status and source/assumption ID. Test totals, ratios, time bins, means, missing samples, same scope, finite numbers, crossing conditions and no double counting.
`cash_model.py` is a small undiscounted cash-cost comparator, not a universal accounting/NPV/IRR/tax model. It rejects missing values, negative outflow inputs and unsupported modes. A more general model requires explicit design and tests.
A blocked cash model need not block a product prototype; it blocks claiming quantified commercial readiness.
