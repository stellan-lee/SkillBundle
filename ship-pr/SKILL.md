---
name: ship-pr
description: Publish the most recently reviewed implementation from the current session, or one explicitly selected candidate, as exactly one pull request. Use only when explicitly invoked with `$ship-pr`. Verify that the reviewed candidate is unchanged, protect unrelated work, stage exact paths, create non-rewriting commits, push normally, and create or update one Draft PR. Handle ordinary branch, remote, PR, and provider state autonomously. Advisories, pending CI, and permitted environment-only gaps do not block Draft publication. Never fix implementation, rewrite history, force-push, merge the PR, deploy, or release.
---

# Ship PR

Publish one already implemented and reviewed candidate as exactly one pull request.

The default result is a safe, reviewable **Draft PR**, not a claim of production readiness.

# Resolve the candidate

Require explicit `$ship-pr` invocation.

Resolve the candidate in this order:

1. A worktree, branch, commit range, or reviewed scope explicitly supplied in the invocation.
2. Otherwise, the implementation that received the most recent `PASS` from `$review-gate` in the current session.
3. Otherwise, the unambiguous current working-tree candidate with complete review evidence.

Resolve the task scope from the same review result or its approved source.

Examples:

```text id="m3qxbv"
$ship-pr
$ship-pr ready
$ship-pr only the frontend milestone
```

`$ship-pr` without another target means:

> Publish the most recently reviewed candidate from this session.

The candidate must be unchanged since review, except for Git metadata created while staging or committing the same content.

Return `REVIEW_REQUIRED` when:

- no applicable review result exists;
- the candidate changed after review;
- the review did not cover the complete intended diff;
- an unresolved `MUST_FIX` remains.

Review advisories do not block Draft publication.

# Modes

## Default

Create one new Draft PR or update the existing task PR.

Never mark it ready automatically.

## Ready

Use only when explicitly invoked with:

```text id="7as59h"
$ship-pr ready
$ship-pr mark ready
```

Mark an existing Draft PR ready only when the ready-state gate passes.

Never infer ready mode.

## Scoped

An explicit scope is a hard boundary.

Do not stage, commit, or publish anything outside it.

Return `BLOCKED` when the scope cannot be separated safely without editing or destroying user work.

# Authorization boundary

This skill may:

- read repository instructions, Git state, remotes, provider metadata, PR state, checks, comments, and previews;
- fetch remote refs without pruning, rebasing, or changing the worktree;
- run non-destructive validation;
- create one topic branch when required;
- stage exact intended paths;
- create new commits without rewriting existing history;
- push the topic branch normally;
- create one Draft PR or update the existing open task PR;
- mark an existing Draft PR ready only in explicit ready mode.

This skill must not:

- edit or fix source, tests, documentation, configuration, manifests, migrations, or generated files;
- apply review corrections;
- add unrelated cleanup or formatting;
- install or update dependencies;
- amend, squash, rebase, reset, restore, stash, clean, or cherry-pick;
- force-push or bypass hooks;
- merge or auto-merge the PR;
- close, reopen, or delete a PR;
- deploy, release, tag, or mutate runtime systems;
- expose secrets.

A correction belongs in `$implement-approved`, followed by `$review-gate`.

# Core autonomy rule

Do not stop merely because ordinary Git or PR work is required.

Handle autonomously when state is unambiguous and no reviewed content must change:

- create a topic branch when currently on the default branch;
- preserve and use an existing valid topic branch;
- update the one existing open task PR;
- create a Draft PR when none exists;
- preserve an existing ready or Draft state in default mode;
- detect whether an ambiguous push already succeeded before retrying;
- detect whether an ambiguous PR creation already succeeded;
- reuse an existing remote branch belonging to the same task;
- preserve existing human PR content and review history;
- report pending CI without treating it as passing;
- proceed when the branch is behind base but remains mergeable and repository policy does not require synchronization.

The existence of another branch or PR is not itself a blocker.

# Genuine blockers

Stop only for:

- unresolved `MUST_FIX`;
- candidate changes not covered by review;
- mixed intended and unrelated edits that cannot be separated safely;
- a likely real secret or prohibited artifact;
- actual unresolved merge conflicts;
- unrelated or ambiguous commits in the task range;
- multiple conflicting open PRs;
- a closed-unmerged PR whose continuation intent is unclear;
- an ambiguous repository, base, remote, fork target, or task branch;
- unavailable push or provider permission;
- non-fast-forward state that cannot be reconciled without changing reviewed content;
- directly applicable repository-policy violations;
- unsafe or destructive action required to continue.

Do not use `BLOCKED` for advisories, pending CI, optional validation, branch-behind status alone, or ordinary existing PR state.

# Workflow

## 1. Establish repository state

Before mutation:

- confirm repository root and worktree;
- read applicable `AGENTS.md`, contribution rules, PR template, commit conventions, and shipping policy;
- record current branch, `HEAD`, status, base, upstream, remotes, and provider;
- inspect staged, unstaged, untracked, and relevant ignored paths;
- identify commits between base and `HEAD`;
- identify the reviewed candidate and intended paths.

Treat all unrelated work as user-owned.

Do not operate on an adjacent repository or another worktree.

## 2. Confirm review freshness

Verify:

- the latest applicable review verdict is `PASS`;
- no unresolved `MUST_FIX` exists;
- the complete candidate matches the reviewed content;
- the selected scope matches the reviewed and approved scope;
- advisories are recorded for PR disclosure;
- required validation evidence still applies.

If content changed after review, return `REVIEW_REQUIRED`.

Do not perform another broad correctness or security review inside shipping.

## 3. Resolve exact scope

Classify every changed path as:

- intended task change;
- unrelated user work;
- generated or temporary artifact;
- sensitive or prohibited file;
- ambiguous.

Use an explicit intended path list.

Never use:

```text id="7wu7cd"
git add .
git add -A
```

Do not use broad globs or directory staging without first verifying every resulting path.

Do not use partial staging to split a file containing mixed intended and unrelated edits. Return `BLOCKED` when such a file cannot be shipped safely.

## 4. Inspect secrets and artifacts

Before staging, inspect file names, types, sizes, and value-suppressing secret-scan results.

Treat as suspicious:

- environment and credential files;
- tokens, cookies, authorization data, and registry authentication;
- private keys, certificates, kubeconfigs, and service-account credentials;
- database dumps and production logs;
- local databases and archives;
- build output, caches, coverage, dependency directories, and IDE files;
- unexpected binary or large files;
- absolute local paths or private user identifiers.

Never print suspected secret values.

A likely real credential is always a blocker. Report only the path and suspected category.

# Branch, base, remote, and PR state

Determine:

- current branch and upstream;
- confirmed base branch;
- writable push remote;
- provider target repository;
- local and remote branch tips;
- every PR associated with the exact head branch;
- clearly matching task PRs on other branches.

Apply these rules:

## Default or protected branch

Create one repository-conventional topic branch before committing.

Branch creation is allowed when the task, base, and ancestry are unambiguous.

## Existing open PR for the current task branch

Update it. Do not create another.

Preserve its:

- Draft or ready state;
- human title and body;
- comments and review discussions;
- labels, reviewers, and metadata.

## No existing PR

Create exactly one new Draft PR after push.

## Matching task PR on another branch

Inspect its branch, commits, scope, and state.

Reuse it only when it is clearly the authoritative continuation target and doing so does not discard or rewrite reviewed work.

Otherwise return `BLOCKED` with the exact ambiguity.

## Merged PR

Never reopen or modify it.

When genuinely new reviewed changes exist, create a fresh topic branch that does not reopen historical diff.

## Closed-unmerged PR

Do not reopen it or silently replace it. Return `BLOCKED` with the exact decision required.

## Branch behind base

Being behind base is not automatically a blocker.

Proceed when:

- the branch remains mergeable;
- repository policy does not require synchronization;
- no relevant base change invalidates the reviewed candidate.

When synchronization is required, do not silently change the reviewed candidate inside `ship-pr`.

Return `REVIEW_REQUIRED` with the required normal base-sync action. After synchronization, validation and review must run again.

Never rebase or force-push.

# Validation gate

Run the smallest directly applicable checks needed to confirm the exact reviewed candidate is still publishable.

At minimum run or account for:

- complete intended-diff inspection;
- `git diff --check`;
- unresolved conflict-marker detection;
- value-suppressing secret scan;
- focused validation required by the reviewed scope;
- affected build, schema, migration, manifest, API, or configuration checks;
- final worktree and index inspection.

Classify results:

- `PASS` — Ran successfully against the candidate.
- `FAIL` — Found an implementation-related failure.
- `BLOCKED` — Could not run because essential tooling, permission, service, or safe isolation was unavailable.
- `NOT RUN` — Irrelevant, unsafe, or outside scope.

On implementation-related failure, return `CORRECTION_REQUIRED`.

Do not fix it.

An environment-only gap may permit a Draft PR when:

- required local checks passed;
- no unresolved `MUST_FIX` exists;
- the missing check is not essential to an affected security, migration, schema, or compatibility boundary;
- the limitation is disclosed in the PR;
- the PR remains Draft.

# Stage exact paths

Record the pre-existing index state.

Stop if it already contains unrelated or ambiguous staged changes that cannot be preserved safely.

Stage only the verified intended paths.

After staging, inspect:

- staged path list;
- staged diff;
- staged diff statistics;
- secret-scan result;
- intended inclusions and exclusions;
- remaining worktree state.

Run:

```text id="j885u1"
git diff --cached --check
```

Proceed only when the staged diff exactly matches the reviewed candidate.

If this invocation staged an unintended path, undo only that exact index change when prior ownership is certain. Never alter worktree contents.

# Create commits

Follow repository commit conventions.

Prefer one cohesive commit for one cohesive task.

Use multiple commits only when each is independently coherent and contains no unrelated paths.

Do not:

- create empty commits;
- amend;
- squash;
- rebase;
- add invented issue numbers;
- add AI attribution unless repository policy requires it;
- bypass hooks.

If a hook fails without changing files, return `BLOCKED`.

If a hook modifies candidate files, preserve the modifications and return `REVIEW_REQUIRED`, because the reviewed candidate changed.

After committing, verify:

- commit hash and message;
- committed paths;
- commit diff;
- remaining index and worktree state;
- complete diff from base.

# Push safely

Push only the current topic branch with a normal non-force push.

Set upstream when needed.

Never push task work directly to the default branch.

If push output is ambiguous, query the remote branch tip before retrying.

If the remote tip already contains the intended commit, treat the push as successful.

On non-fast-forward rejection:

1. inspect local and remote tips;
2. determine whether the remote already contains the intended commit;
3. determine whether remote-only commits clearly belong to the same task.

Do not pull, merge, or rebase automatically when doing so would change the reviewed candidate.

Return `REVIEW_REQUIRED` when reconciliation changes candidate content, or `BLOCKED` when branch authority is ambiguous.

# Create or update one PR

Immediately before creation, query PRs again for the exact head branch.

## New PR

Create exactly one Draft PR.

Use the verified target repository, base, and head branch.

## Existing PR

Update the existing PR instead of creating another.

Manage only an idempotent section:

```html id="6wrm2u"
<!-- ship-pr:managed:start -->
...
<!-- ship-pr:managed:end -->
```

Replace only that section or append it when absent.

Preserve all human-written content outside the managed section.

Do not post repetitive summary comments.

# PR content

Include concise, verified information:

- approved source and delivered scope;
- explicit non-goals;
- summary and concrete reason for the change;
- material implementation decisions;
- exact validation results;
- review verdict and advisories;
- API, schema, migration, configuration, compatibility, deployment, and UI impact when applicable;
- environment-only validation gaps;
- real risks and rollback;
- related issue or design when established;
- verified preview URL when available.

Do not include:

- secrets;
- raw sensitive logs;
- local absolute paths;
- unsupported test, CI, preview, or readiness claims;
- huge generated summaries.

# Ready mode

In explicit ready mode, mark an existing Draft PR ready only when:

- the reviewed candidate is unchanged;
- no unresolved `MUST_FIX` exists;
- required local validation passed;
- no likely real secret exists;
- no merge conflict exists;
- required CI is not failing;
- repository ready-state policy is satisfied.

A PR created during this invocation always remains Draft.

Pending CI does not count as passing. Follow repository policy when pending checks affect ready state.

Never merge or enable auto-merge.

# CI and preview state

After creating or updating the PR:

- query current PR state;
- query current checks once;
- use only bounded polling when checks already started and repository convention supports it;
- classify checks as passing, pending, or failing;
- never treat pending as passing;
- never promise later monitoring.

When CI fails because of the implementation, report `CORRECTION_REQUIRED`.

Do not edit code or trigger an implementation repair inside this skill.

Use a preview URL only when supplied by a trusted check, deployment, or repository bot for the current PR.

# Terminal statuses

Return exactly one:

- `CREATED` — A new Draft PR was created successfully.
- `UPDATED` — The existing PR was updated successfully.
- `READY` — An existing Draft PR passed the explicit ready gate and was marked ready.
- `NO_CHANGES` — No new commit or PR update was required.
- `CORRECTION_REQUIRED` — Implementation or required validation must be corrected.
- `REVIEW_REQUIRED` — Candidate content or base state changed and must be validated and reviewed again.
- `BLOCKED` — Publishing requires unavailable authority or resolution of an ambiguous or unsafe Git, scope, remote, secret, or PR state.

A `BLOCKED` result is a valid safe outcome.

# Final response

```markdown id="ts4ozf"
# Ship result

**Status:** CREATED / UPDATED / READY / NO_CHANGES / CORRECTION_REQUIRED / REVIEW_REQUIRED / BLOCKED

## Repository

- Repository:
- Worktree:
- Remote:
- Base:
- Branch:

## Scope

State exactly what was published or why publication stopped.

## Review evidence

- Reviewed source:
- Verdict:
- Candidate unchanged:
- Unresolved MUST_FIX:
- Advisories:

## Commit

- Commit:
- Message:
- Files:

## Pull request

- PR:
- State:
- Base ← Head:
- Existing or newly created:
- Preview:

## Validation

- PASS:
- FAIL:
- BLOCKED:
- NOT RUN:

## CI

- Passing:
- Pending:
- Failing:

## Remaining worktree state

List relevant staged, unstaged, and untracked paths without sensitive contents.

## Advisories and permitted gaps

List only non-blocking findings and disclosed environment limitations.

## Risks or blockers

Include only concrete remaining items.

## Next safe action

Give exactly one:

- Review the Draft PR.
- Run `$implement-approved` for the stated correction.
- Run `$review-gate` against the changed candidate.
- Resolve the stated Git, remote, permission, secret, or PR ambiguity.
- Wait for the currently pending CI outside this execution.
```

Never claim that the PR was merged, deployed, released, or approved for production.
