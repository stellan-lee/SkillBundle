# Task authorization, candidate identity, and resume

The parent owns task state. Worker results, prior files or the most recent draft cannot grant new authority. No extra approval form, hash or user-facing command is needed.

An explicit `$deliver-pr` for an identifiable bounded task authorizes normal in-scope design, implementation, verification and Draft PR publication under existing user/repository/tool permissions. It is not a grant to add product behavior, access new repositories, alter production, change security policy, destroy data or override required confirmations. Bind the original Why/What, non-goals, acceptance and target repo; reuse any earlier `$investigate` plan as supporting evidence, not as an approval prerequisite.

Autonomously resolve routine technical choices consistent with the task. Escalate only missing business behavior, compatibility/data-retention/risk choices, new ownership/contracts or an authority/access gap. Ask one precise question with evidence and recommendation. A material decision may change the authorized scope only after the user answers; routine corrections do not require repeated approval. If the task or repository is genuinely ambiguous, clarify before mutation.

Keep concise task notes with:
- Original task invocation, authorization boundary and material product decisions.
- Authorized repositories, worktrees, branch/base and user-work exclusions.
- Candidate version/diff covered by actual validation and independent review.
- Completed work, pending roles, defects, correction attempts and next hypothesis.
- Existing task Draft PR identity, head/base and observed CI state.

The conversation suffices while accessible. For long runs, checkpoint only in an already-authorized scratch location; otherwise give a compact resume note. Do not modify protected `.git`, installed skills or agent configuration for checkpointing or commit task state in the product PR. Do not promise unattended continuation after the session ends.

On resume, inspect current Git/provider state. Treat notes as pointers, not proof that branch, candidate, tests, review or PR are unchanged. Preserve unrelated user edits, reuse only applicable evidence, and restart at the earliest invalid gate. If changes cannot be isolated safely, stop only the affected work for a decision.

A runtime interruption is PAUSED, not a design defect. Repeated failure without progress calls for new diagnostics or appropriate model escalation, not identical retries. At any stop, explain remaining work and ask only for the missing decision or permission.
