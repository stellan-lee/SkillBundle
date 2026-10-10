# Publish one reviewed Draft PR

Only the parent publishes. This is a narrow procedure, not another reasoning agent. Use an authorized provider connector or existing authenticated CLI; do not add credentials, broad permissions, new providers, or production services.

## Before publishing

Confirm the actual repository, push remote, base, topic branch, task-authorized scope, current validation, independent PASS, and absence of unresolved MUST_FIX. Inspect both staged and unstaged changes and intended untracked files. Exclude unrelated user work, workflow scratch data, credentials, and secrets. Stage exact paths/hunks; never use blanket staging over a dirty worktree.

Locate an existing PR for the exact repository and head/base branch; update it instead of creating a duplicate. Preserve human-written description content and review history. Do not reuse a similarly titled PR without identity evidence. A closed/merged task may require a genuinely new continuation decision; do not reopen or republish blindly.

## Git boundary

Create/reuse a safe topic branch and make normal new commits. Do not amend, rebase, force-push, reset, clean, rewrite history, or merge a PR. Do not mark ready or enable auto-merge. No deployment, release, or tags.

When base synchronization is actually required, the parent may perform a normal base merge before renewed checks, provided it is safe for existing work. Resolve only conflicts derivable from the approved scope. Then rerun affected validation and independent review. Shipping must not repair a candidate after its final gate without returning to that loop. Do not synchronize merely for cosmetic branch freshness.

## Publication

Push normally, create/update a **Draft** PR, read it back, and verify head/base and Draft state. Inspect current CI. On a provider timeout, query current PR state before retrying creation. Code-related CI failures return to correction and update the same PR. Pending CI stays pending; do not wait indefinitely or claim future completion.

The PR describes task-authorized outcome and non-goals, material implementation decisions, actual checks, independent review, known limitations/advisories, and relevant compatibility/operational impact. Use the repository's PR template proportionally; avoid a second giant design document. Do not include raw private logs or unnecessary local paths.

One approved repository normally means one task Draft PR. For explicitly approved multi-repository delivery, track one Draft PR per repo and dependency/merge-order requirements without merging any of them. No hidden extra repositories or PRs.
