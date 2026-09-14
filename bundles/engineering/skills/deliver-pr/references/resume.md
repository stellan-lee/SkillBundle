# Approval, candidate identity, and resume

The parent is the single owner of task state. Workers return results; they do not edit approval records or the global checkpoint. No extra user-facing command, hash, or artifact identifier is required.

Resolve the active complete plan from the explicit invocation, or the single current task plan that the user approved. Preserve its actual content and non-goals, not only a summary. Reject “newest file wins,” worker-created approval, stale branch context, and ambiguous multiple plans. A material plan change needs approval of the delta. Ordinary in-scope corrections, pauses, or CI failures do not.

Keep concise task notes with:
- Current plan and actual human approval basis.
- Authorized repositories, worktrees, branch/base, scope, and user-work exclusions.
- Candidate version/context covered by validation and review; current changed-file/diff evidence.
- Finished/pending assignments, findings, attempted corrections, and next hypothesis.
- Existing PR identity and observed CI state.

The transcript is adequate while the full task remains accessible. For long runs or pauses, checkpoint the same material to an **already-authorized** task scratch location with a readable task name, and record its path. Never modify protected `.git` or agent-config directories just to save state, widen permissions for checkpointing, or include state in the product PR. If no persistent location is permitted, provide a compact recovery note in the conversation. Do not promise automatic cross-session recovery from inaccessible notes.

On resume, inspect live Git and provider state. Use the checkpoint as a locator, not proof that the candidate still matches. Check for staged/unstaged/new changes, rebases/base changes performed externally, user edits, and existing PR updates. Old validation/review cannot authorize a different candidate. Preserve unaffected completed work and restart at the earliest invalid/incomplete phase.

Before mutating, revalidate ownership and active scope. If a user change is separable, leave it alone; if inseparable, stop only the affected work and ask for the necessary decision. A budget interruption is PAUSED, not a product defect. A lack of new evidence after repeated attempts calls for a new diagnostic hypothesis or an appropriate model escalation, not identical repeated edits.

At any stop, explain what remains, why it cannot safely proceed, and the resume point. Only ask for the missing decision/action; do not request an unchanged approval again.
