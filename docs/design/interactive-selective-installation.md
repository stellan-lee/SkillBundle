# Interactive bundle and individual-item installation

Status: approved by the user on 2026-09-19.
Date: 2026-09-19.

## 1. Background & Context

The user wants a terminal installer that can select one or several skills or
subagents across collections, while retaining direct installation of complete
bundles such as engineering and deck. Today the root command installs entire
collections; separating create-deviceshifu solved only one example of this problem.

There are currently five skills and 22 standalone subagents. Skill-local
`agents/openai.yaml` files are metadata belonging to their skill, not separately
installable subagents. Engineering owns whole skill directories and role TOMLs;
deck records individual files; create-deviceshifu owns one complete skill directory.
Each manager has its own state, backup rules, and transaction boundary.

The existing engineering/deck workflows reference custom agents. Installing their
skill files alone must not silently install agents or imply that every workflow
capability is available. Supplied skill instructions remain content, not authority
for this maintenance task.

WHY: users need a convenient way to install only the capabilities they choose,
without memorizing identifiers or accepting an entire collection's agents.
WHAT: interactive bundle selection and individual skill/subagent selection, with
matching noninteractive commands and correct lifecycle management.
HOW: a shared catalog and terminal selection frontend above the existing managers;
item-scoped operations extend those managers and reuse their ownership records.

## 2. Goals and Non-Goals

Goals:

- Launch a TUI with `./skills install` and choose Bundle mode or Skill mode.
- In Bundle mode, select one or several complete collections.
- In Skill mode, independently select skills and subagents across collections.
- Display the exact selection, target scope, and any missing companion agents.
- Install only explicitly selected items, including all resources inside a selected
  skill; never automatically add custom agents or another skill.
- Retain direct bundle commands and support scriptable individual selection.
- Support partial installs, later additions, updates, status, selective removal,
  and expansion from a partial install to a complete bundle.
- Preserve current backup, conflict, migration, model-policy, and scope behavior
  except for documented changes needed for partial installation.

Non-goals:

- Changing workflow prompts, model defaults, or Codex configuration.
- Installing system packages, Python/Node dependencies, or remote downloads.
- A second ownership database, dependency solver, or plugin marketplace.
- Automatically migrating unmanaged or differently scoped installations.
- Proving runtime agent/model availability from installed files.

## 3. Proposed Design

### User interaction

`./skills install` opens the terminal UI when attached to an interactive terminal.
`./skills install --tui` explicitly requests it. Direct commands with a collection
continue to work without a UI. No terminal means no implicit prompting: print the
noninteractive alternatives and return without filesystem changes.

Flow:

1. Choose **Bundle mode** or **Skill mode**.
2. Select items with arrow keys and Space; Enter advances; Escape goes back or
   cancels. Provide search/filtering for the 22 agents and a selected-item count.
3. Choose user or project scope, unless already supplied by CLI flags. For project
   scope, accept and validate an existing directory; display the resolved path.
4. Show a human-readable preview: selected bundles or individual skills/agents,
   originating collections, additions, already-installed items, conflicts, and
   companion-agent notices. Allow returning to selection.
5. Confirm installation and run the existing per-collection preflight/transactions.
   Print the final result and any backup locations after restoring the terminal.

Nothing is preselected on a fresh selection screen. Skill mode groups skills and
subagents by source collection and visibly distinguishes the two types. The user
can select only subagents, only skills, or any combination. Search must retain
selections that are outside the current filtered view. Terminal resizing must not
lose selections. Cancellation, EOF, Ctrl-C, or a preflight error writes nothing.

Use the Python standard library terminal facilities, with curses on supported
interactive terminals, avoiding mandatory third-party installation. If the terminal
cannot initialize the full-screen UI, offer a numbered selection frontend using the
same catalog and plan; never silently install defaults. The noninteractive CLI is
always available. Restore terminal settings on success and failure.

### Command interface

Existing bundle commands remain:

```sh
./skills install engineering --user
./skills install deck --project /absolute/project
./skills install all --user --dry-run
```

Proposed individual-item commands use repeatable singular options, with names
matching installed native skill/subagent names:

```sh
./skills list --mode skill
./skills install --mode skill --skill investigate --skill deck-review --user
./skills install --mode skill --agent repo_mapper --agent deck_visual_reviewer --user
./skills update --mode skill --skill investigate --user
./skills uninstall --mode skill --agent repo_mapper --user
./skills status --mode skill --user
```

`--mode bundle` is optional for explicit collection commands. Reject a collection
argument combined with item selectors, unknown names, ambiguous names, an empty
explicit selection, or options that cannot apply to any selected item. Continue
supporting `--dry-run`, `--project`, `--codex-home`, and applicable backup/model flags.
Skill-mode status without selectors reports installed individual items across
collections. Mutating skill-mode commands require explicit selected items unless
selection is being collected interactively.

### Catalog and companion-agent notices

Construct one catalog from the registered collections: each entry identifies its
collection, type, stable native name, concise description, and source path. Read
skill frontmatter/UI metadata and native TOML metadata without importing or
executing skill content. Validate unique names by type and source paths beneath
the declared collection before selection. Provide explicit registry metadata for
agent directories rather than guessing between `agents/` and `subagents/`.

Record companion-agent relationships in small collection-owned metadata, reflecting
the existing workflow references. These are availability notices, not implicit
install dependencies. The preview lists referenced agents absent from both the
chosen scope and selection. Users may return and select those agents, or explicitly
continue with the smaller selection. Do not silently substitute deep/base agents,
select every agent, or assert that an existing file is a functioning runtime agent.

### Ownership and lifecycle

Keep each collection manager as the authority for paths, ownership, original-file
restoration, backups, locking, and rollback. Add a common selection contract at the
root adapter boundary, translated into manager skill/agent selectors. Do not create
an individual-install state directory competing with bundle state.

A selected skill is its complete directory, including assets, references, helper
scripts, and skill UI metadata. A selected standalone agent is its one native TOML.
Management state and the engineering management helper remain installation metadata;
no unselected skill, subagent, or dependency is copied.

Operation semantics:

- **Install selected items:** add missing selected items; preserve all unselected
  items and ownership. Already-managed selected items are reported as installed
  and left unchanged; updating their contents requires `update`.
- **Install a bundle:** add all missing items and mark full-bundle intent. Existing
  managed content is preserved, including local edits. This can complete a partial
  install without first uninstalling it. Unowned collisions still fail normally.
- **Update selected items:** replace only the selected managed items using their
  manager's existing local-edit/backup rules. Refuse selected uninstalled items;
  use install to add them. Preserve every unselected ownership entry and file.
- **Update a collection without selectors:** retain its recorded installation
  intent. Full-bundle installations reconcile the complete current bundle;
  partial installations update only their installed selection, without expanding.
- **Uninstall selected items:** remove/restore only the selected owned items,
  leaving all others and their recovery records intact. Empty installations remove
  active state/management helpers as appropriate and retain backups.
- **Uninstall a collection:** remove all items it owns, whether full or partial.

Persist full-versus-selected intent and per-item installed source versions, since
partial updates can contain mixed revisions. Existing states are full-bundle
installations by default and their previous aggregate version supplies initial
per-item version evidence. A selective uninstall changes the remaining installation
to selected intent. Status reports installed items and versions without implying
that a partial install is a complete bundle.

Old engine states continue to migrate through their established paths. Engineering
4.1.0 deviceShifu retirement remains supported; selective operations must not cause
unrelated retirement or accidentally claim standalone ownership. Full migration
from legacy v3.1 remains a bundle operation; explain this requirement if a selective
operation encounters unmigrated legacy state.

### Components and transaction flow

Keep the executable `skills` as the public entry point. Extract catalog, UI, and
selection planning into small root-local Python modules as needed to avoid one
large script. Separate terminal rendering from the selection model so both TUI
and noninteractive commands produce the same immutable operation plan.

The root command resolves paths, validates the catalog/selection/options, groups
items by collection, and preflights every affected collection before writes. A
failure in a later collection still reports earlier completed collections; do not
claim cross-collection atomicity. UI code never copies files or edits ownership.
Managers validate selections again rather than trusting paths supplied by the UI.

## 4. Alternatives Considered

A separate generic individual-item installer would reduce initial manager changes
but produce overlapping ownership when a user later installs a complete bundle.
Reject it: update/uninstall could remove another manager's content.

Turning every skill and every agent into a separate collection would avoid bundle
selection internals but fragment the registry and duplicate lifecycle metadata.
It would also make full bundles an additional composition layer. Retain the three
collections and introduce item selection within their existing ownership systems.

A third-party TUI framework could improve styling and portability, but would add a
bootstrap/dependency requirement to today's offline standard-library installer.
Use a standard-library implementation with a noninteractive fallback first.

## 5. Risks and Open Questions

- Engineering and deck have different backup models. Preserve their policies and
  validate selective ownership behavior separately, rather than flattening them.
- Partial installs may lack agents required by a workflow. Explain missing companion
  agents before installation without adding them implicitly.
- Bundle expansion changes the prior deck behavior that rejects any repeat install.
  Document the additive semantics and protect existing local modifications.
- Mixed item versions require explicit state representation; the collection version
  alone must not falsely label untouched items as upgraded.
- Terminal size, curses availability, and interruption handling need real PTY tests.
- Cross-collection mutations remain sequential and are not crash-atomic; preserve
  preflight, backup evidence, and truthful partial-failure reporting.

No remaining product question is needed to write this proposal. The exact UI copy
and module split can be settled during implementation without changing the behavior.

## 6. Impact

Users gain one interactive entry point and predictable individual selection while
existing explicit bundle commands continue to work. No personal installation is
modified during development or tests. Bump changed collection versions and refresh
any affected deck checksums/manifests, preserving historical import provenance.

The main maintenance cost is adding selection-aware planning to existing managers
and coverage for both modes. Catalog discovery reads only the small local repository;
no network is required. No global package dependency is introduced.

Roll out by validating old full installs, fresh partial installs, and their
transitions, then documenting the TUI, scriptable examples, and recovery behavior.
Review the final implementation before committing/pushing under the session's
existing publication instruction.

## 7. Success Criteria

- An actual PTY session selects one skill, multiple skills across collections,
  agents only, mixed items, and complete bundles; the copied runtime items match
  the confirmed selection exactly.
- Search, resize, Back, Escape, Ctrl-C, and EOF preserve terminal usability and
  cause no unintended writes. Noninteractive commands never hang awaiting input.
- Individual installs can add items incrementally and expand to a complete bundle.
- Selective updates/uninstalls leave unselected content and ownership byte-identical,
  including local edits, original restoration metadata, and deck model policy.
- Fresh and existing user/project installations respect CODEX_HOME, spaces in paths,
  unowned-file refusal, backups, symlink checks, locks, and rollback.
- Existing bundle integration suites pass; new tests cover catalog validation,
  selection planning, mode transitions, migration, and injected partial failures.
- The final review checks ownership and lifecycle correctness independently of
  whether tests pass; validation records state exactly what was exercised.
