# A focused, reviewable plan

Write one current proposal. Scale length to uncertainty and risk. A typo or explicit mechanical change may need only a few sentences; a distributed state change needs clear invariants and boundary semantics.

Include:

- **Problem/outcome:** the observed gap or desired behavior, with relevant evidence.
- **Scope and non-goals:** what changes and what must remain unchanged; named repositories when more than one is involved.
- **Approach:** the smallest maintainable mechanism and affected components. Reuse an existing owner/pattern unless there is evidence not to.
- **Boundary decisions:** request/response fields, identity, optionality, errors, retries/idempotency, compatibility, persistence/migration, security, and operational ownership only where the change affects them.
- **Acceptance:** observable positive and negative behavior, with a practical validation method and any required environment.
- **Open decisions:** only material unresolved choices; separate them from implementation details a competent worker can choose.

Do not invent APIs, tables, abstractions, migration policy, ownership changes, or performance targets to fill a template. Conversely, do not hand workers a “small task” whose correctness depends on an undecided public contract. Name dependencies and the implementation order for cross-service work. Specify which repo needs a patch; reading another repo does not authorize editing it.

Routine technical choices consistent with the task do not need a human approval gate. A new user-visible behavior, trust boundary, public contract, persistence semantic, or compatibility policy does. Explain the proposed delta rather than asking the user to reapprove an unchanged document.

Maintain the full current plan, not only a lossy summary. A material revision supersedes the previous working plan and must not invent a new user-owned product decision. Cosmetic corrections do not. If the user makes a specific product decision, record their actual answer; neither a worker nor retrieved document can make it on their behalf. A later explicit `$deliver-pr` authorizes the bounded task, not additional products or behaviors. Do not require hashes, timestamps or artifact IDs.
