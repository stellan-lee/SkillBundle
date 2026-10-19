# Lightweight workflow visualization

Use this reference when a read-only investigation explains how an action moves through services, background jobs, persisted state, or important branches. It is a **presentation of traced evidence**, not a replacement for tracing or a request to create/update diagrams in the repository.

## When to draw

- Prefer **one Mermaid `flowchart TD`** near the beginning of the answer when the user asks how something works, why a flow fails, or what a proposed change affects.
- For a change/bug plan, show the **current** behavior first when useful; show a proposed flow separately only if it materially clarifies the proposed change, labeled **Proposed**.
- Skip the diagram when the question is only about a static config/value, an isolated fact, or when ordering is irrelevant. Never delay a short answer merely to fill a diagram.
- Do not produce a new diagram file, UI, runtime dependency, or generated documentation unless the user explicitly requests an artifact.

## Choose the granularity

- **Functional/business level (L1):** one node per meaningful action or decision: start operation, persist intent, call another service, accept an artifact, publish, update a visible state.
- Target **5–9 nodes**. Allow up to **12** when a key branch would otherwise disappear. Beyond that, split into named workflows (e.g. Generate Driver vs. Publish Driver) and link them in prose.
- Use human-readable **verb + object** labels, ideally 2–6 words. Mention a service only when it matters for responsibility. Do not create nodes for handler names, parsing JSON, validation helpers, log messages, or every DB transaction.
- Keep a single top-to-bottom direction. No swimlanes/subgraphs by default, no sequence diagram unless exact request/response ordering is the point, and no decorative styling.
- Show **main path + important failure/alternative path**. Use one decision diamond only where evidence supports an actual branch. Represent async polling as one “Monitor status” action, not a misleading self-loop; describe retry/backoff in prose unless it changes the business outcome.

## Grounding and fidelity

1. Trace the user/UI/API entry point, ownership checks, durable intent, remote calls, completion criteria, and the real end state. Follow actual current code, not historical designs or comments alone.
2. Identify the exact checked branch/commit and evidence anchors (file + symbol; lines when useful). Every **load-bearing** diagram step must be backed by source or a clearly attributed runtime observation; after the diagram, give a compact step-to-source map (group related nodes).
3. Keep **generation, publication, and runtime readiness** distinct when their states and evidence are distinct; similarly distinguish a queued action from a completed one.
4. An unresolved condition, uncertain ordering, missing source, or unexecuted path must be marked **inferred/unverified**, never silently presented as observed. If a reliable flow cannot be established, state that and diagram only the verified portion (or omit the diagram).
5. Make the diagram consistent with the explanation, error branches, and acceptance criteria. A workflow diagram is not proof of actual runtime success. Never invent endpoints, API responses, statuses, hidden retries, or a transition to a success state.

## Example (illustrative, not a statement about any repository)

```mermaid
flowchart TD
    A["Start onboarding"] --> B["Save generation intent"]
    B --> C["Start Agent workflow"]
    C --> D{"Agent outcome?"}
    D -->|Failed| X["Record failure"]
    D -->|Completed| E["Accept generated driver"]
    E --> F["Publish driver to Git"]
    F --> G{"Published?"}
    G -->|Yes| H["Mark DEPLOYED"]
    G -->|No| I["Retry or stop"]
```

Keep routine validation, in-progress polling, background scheduling, and exact API/DB mechanics in one or two short sentences beneath the diagram. Do not imply `DEPLOYED` equals running or `READY` without runtime evidence.

## Output shape

1. One or two sentences: what this workflow actually does, and the boundary of the investigated flow.
2. The **minimal Mermaid workflow** (when helpful).
3. **Key behaviors**: at most three important observations, exceptions, or gaps.
4. **Evidence**: a short source map and checked version/ref; clearly label unverified claims.
5. For a requested fix/change: the normal proportionate plan, non-goals, and acceptance checks. For behavior-only questions: **do not manufacture an implementation plan**.

If Mermaid rendering is unavailable, keep the fenced Mermaid source and provide a compact linear text summary. Do not replace a simple workflow with a large architecture diagram.
