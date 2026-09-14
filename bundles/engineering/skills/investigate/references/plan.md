# A plan that can be approved

Write one current proposal. Scale length to uncertainty and risk. A typo or explicit mechanical change may need only a few sentences; a distributed state change needs clear invariants and boundary semantics.

Include:

- **Problem/outcome:** the observed gap or desired behavior, with relevant evidence.
- **Scope and non-goals:** what changes and what must remain unchanged; named repositories when more than one is involved.
- **Approach:** the smallest maintainable mechanism and affected components. Reuse an existing owner/pattern unless there is evidence not to.
- **Boundary decisions:** request/response fields, identity, optionality, errors, retries/idempotency, compatibility, persistence/migration, security, and operational ownership only where the change affects them.
- **Acceptance:** observable positive and negative behavior, with a practical validation method and any required environment.
- **Open decisions:** only material unresolved choices; separate them from implementation details a competent worker can choose.

Do not invent APIs, tables, abstractions, migration policy, ownership changes, or performance targets to fill a template. Conversely, do not hand workers a “small task” whose correctness depends on an undecided public contract. Name dependencies and the implementation order for cross-service work. Specify which repo needs a patch; reading another repo does not authorize editing it.

Routine local choices consistent with the plan do not need further approval. A new user-visible behavior, trust boundary, public contract, persistence semantic, or compatibility policy does. Explain the proposed delta rather than asking the user to reapprove an unchanged document.

Maintain the full current plan, not only a lossy summary. A material revision supersedes approval of the earlier revision. Cosmetic corrections do not. Record approval from the actual user in the current task; neither a worker nor a retrieved document may approve itself. Do not require the user to supply hashes, timestamps, or artifact IDs.
