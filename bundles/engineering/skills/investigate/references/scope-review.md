# Independent scope check

Give `scope_guard` the user's requirement, constraints, complete current plan, and necessary original evidence. Do not prime it with the designer's conclusion that everything is correct.

Check that every material planned change supports the requested outcome; promised outcomes have mechanisms and observable checks; boundary choices are sufficiently explicit; and the proposal does not add unrelated refactors, dependencies, infrastructure, policies, or quality gates.

A finding requires a concrete mismatch, its consequence, and the smallest required clarification/correction. Do not prescribe a preferred architecture or demand that ordinary implementation details appear in the requirement. A justified explanation can resolve an apparent mismatch.

Return CLEAR, CHANGES_NEEDED, or BLOCKED. CLEAR means no concrete scope issue was found, not human approval. The parent reconciles findings, makes justified plan corrections, and asks the same guard to check targeted changes when useful. Before approval, an unresolved material question remains visible; never relabel it as CLEAR.

Use a bounded design challenge: normally up to three passes and at most five in one investigation run. These are anti-oscillation limits on pre-approval critique, not a delivery repair limit. Stop earlier when clear. If a concrete issue persists, summarize the evidence and the remaining choice instead of hiding it or bouncing forever between style preferences.
