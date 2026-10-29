# Evidence-driven, read-only investigation

Start with the bounded question or desired change, not an open-ended audit. Reuse supplied context after checking relevance and freshness. Follow [understand.md](understand.md): no document or implementation-plan artifact is required, and clarity does not grant delivery authority.

For a bug, compare expected and observed behavior, affected version/environment and the earliest supported divergence. Trace plausible hypotheses through source and existing logs/tests. For a feature, establish the desired behavior, current gap and relevant impact. Do not invent a root cause for a feature request.

`repo_mapper` locates code; `flow_tracer` follows real branches and state/error paths; `contract_analyst` compares affected boundaries; `docs_checker` verifies version-specific primary sources. Use only read-only roles in this phase. Defer reproductions, generated fixtures, test/build execution with side effects, and `behavior_verifier` to Deliver after the entry gate passes.

Every load-bearing result includes a file/symbol, existing evidence or exact source reference. Label observed facts, inferences and unknowns. Correlation, historical similarity and an unrelated passing test are not causal proof. Missing access is missing evidence, not proof that behavior works or fails.

When execution is needed to verify a hypothesis, state that it has not run. A relevant future acceptance check may be identified without executing it in Chat. Do not fabricate a reproduction or bypass the read-only boundary to increase confidence.

Expand inspection only for concrete dependencies. Report adjacent nonblocking defects without fixing them. Stop when the question is answered or a material uncertainty needs clarification. Keep conclusions in the conversation, avoid secrets and do not write persistent task artifacts during Understand.
