# Evidence-driven investigation

Start with the bounded symptom or desired change, not an open-ended audit. Reuse supplied issue/log/file context after checking relevance and freshness. Do not require the user to restate the task in a template.

For a bug, establish expected versus observed behavior, affected version/environment, and the earliest known divergence. Enumerate only plausible hypotheses supported by an entry point, observation, or contract. Use the cheapest discriminating check, not exhaustive code reading. A feature request instead needs a capability/gap map and impact assessment.

`repo_mapper` returns locations, not causal certainty. `flow_tracer` follows real branches, state transitions, retries, and error propagation. `contract_analyst` compares both sides at the relevant versions. `docs_checker` verifies exact version-dependent claims with primary sources. `behavior_verifier` records an actual run, a failed reproduction, or why it could not run.

Every load-bearing result includes a file and symbol (line range when useful), command result, or exact source reference. When explaining execution flow, trace the actual entry point, remote calls, persisted state, completion boundary and important failure paths before presenting a minimal workflow; use [workflow.md](workflow.md) for the visualization rules. A workflow is an evidence summary, not a runtime test. Label facts as observed, inferred, or unverified. Correlation, a similar historical bug, a single grep hit, and a passing unrelated test are not causal proof. Missing access is missing evidence, not a failed product requirement.

Prefer confirming a minimal reproduction and the causal path. When reproduction is unavailable, the plan may still be useful, but state the reduced confidence and the exact unverified assumption; do not fabricate an execution result. A future fix must have an acceptance check that distinguishes it from the current failure.

Search relevant files first. Expand scope only when a concrete dependency requires it. Report adjacent nonblocking defects without fixing or fully investigating them. Stop when the question is answered well enough to choose a safe plan, or when a material uncertainty needs a specific decision. Return compact results; retain raw logs only in authorized task artifacts and never expose secrets.
