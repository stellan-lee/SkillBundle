# Focused implementation

The parent binds the explicitly authorized task and assigns work; the worker does not expand the task, approve new product behavior, design an unrelated feature, or manage delivery.

Each assignment identifies the full task-authorized behavior relevant to it, constraints, owned paths, dependencies, preserved interfaces, acceptance checks, and expected return. Pass original governing contract excerpts or accessible paths, not only the parent's interpretation. A task is complete when its assigned outcome is implemented and its proportional local checks have run.

Default to one source writer for the current worktree. `test_author` is also a writer: serialize it with implementation unless the parent establishes disjoint ownership, independent fixtures, stable interfaces, and safe integration. Separate files alone do not establish independence. Do not allow concurrent writers to modify shared manifests, schemas, generated code, or global fixtures.

Multiple implementers require an explicit non-overlap/integration plan or separate authorized worktrees. Integrate all pieces before final validation/review. The integrated candidate, not individual branch PASS results, is what ships. Never treat a worktree path as permission to overwrite user changes.

The implementer owns necessary unit tests for its change. Use a separate test author for independent regression, contract, or E2E coverage, not a trivial extra test by default. Test authors may write only owned tests/fixtures; they cannot weaken expected behavior to accommodate a broken implementation.

Prefer small behavior-focused patches. No unrelated cleanup, dependency upgrade, formatting sweep, suppression of errors, disabling tests, or new abstractions without a concrete need within scope. Routine engineering choices and in-scope fixes need no additional approval. For a true contradiction or missing material decision, return NEEDS_DECISION with evidence and the smallest unanswered question; do not guess.

Workers leave product changes uncommitted and normally unstaged. The parent owns integration, Git operations, and PR updates. Record owned changed paths, checks actually run, and any incomplete behavior. Never claim passing tests merely because test code was added.
