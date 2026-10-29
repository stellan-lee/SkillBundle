# SkillBundle

Maintain and install engineering, presentation, and deviceShifu skills from one repository.

The root `skills` command manages three collections independently or together. Each
collection includes its skills, supporting resources, and management tools. Only
engineering and deck install custom agents.

| Collection | Version | Skills | Custom agents |
| --- | --- | --- | --- |
| [engineering](bundles/engineering/README.md) | 4.6.0 | `investigate`, `deliver-pr` | 18 |
| [deck](bundles/deck/README.md) | 1.2.0 | `deck`, `deck-review` | 4 |
| [create-deviceshifu](bundles/create-deviceshifu/README.md) | 1.2.0 | `create-deviceshifu` | 0 |

## Engineering workflow

Engineering uses **Understand → Deliver**, not a mandatory Design Doc or approval
pipeline. Understand first inspects the relevant repository in read-only mode and
resolves the goal, expected behavior, scope and acceptance criteria. An unclear
requirement stops delivery before mutations. Clarification preserves an existing
delivery request, so implementation resumes automatically once clear. Discussion-only
requests stay read-only until the user explicitly asks for delivery.

`$deliver-pr` is the end-to-end entry; `$investigate` is an optional read-only Chat
entry. Existing names, native roles and installer behavior are retained. The bundled
user-level instructions route plain-language requests by intent; project-only users
may use explicit skills or merge the optional workflow snippet. Review the
[engineering guide](bundles/engineering/README.md) for boundaries and migration.

## Interactive installation

Requires **Python 3.11+**. From this checkout, run:

```sh
./skills install
```

Choose **Bundle mode** to select complete collections, or **Skill mode** to select
individual skills and subagents from any collection. Use arrows and Space to select,
Enter to advance, and Escape to go back or cancel. Press `/` to search, type a
query, then Enter to return to selection; filtered-out choices stay selected. Then choose user/project scope and review the exact selection
before confirming with `y`. Nothing is selected automatically.

A selected skill includes its references, templates, helper scripts, and UI metadata.
Standalone subagents are separate choices. If a skill references agents you have not
selected or installed in that scope, the preview explains what is missing. You can
add them or continue with just your chosen items; no dependency is installed silently.

Scope may be supplied in advance with `./skills install --user` or
`./skills install --project /absolute/project`. The full-screen UI has a numbered
terminal fallback. Without an interactive terminal, use explicit commands below.
The installer needs no network or third-party Python packages. Deck's optional
helpers have [separate dependencies](bundles/deck/skills/deck/scripts/README.md).

## Direct commands

Install a whole bundle, or list and install individual items without a TUI:

```sh
./skills list
./skills list --mode skill
./skills install engineering --user
./skills install deck --user
./skills install create-deviceshifu --user
./skills install all --user --dry-run

./skills install --mode skill --skill investigate --skill deck-review --user
./skills install --mode skill --agent repo_mapper --agent deck_visual_reviewer --user
./skills install --mode skill --skill deck --agent deck_visual_reviewer --user
```

Repeat `--skill` and `--agent` to select multiple items. A bundle name cannot be
combined with individual selectors. Use `--dry-run` for a preview without changes.
All commands support `--project PATH` instead of `--user`; choose the scope explicitly.
Use `python3 skills ...` if direct execution is unavailable. From another directory,
invoke the root command by its absolute path. Keep its accompanying Python modules
in the checkout. `./skills --help` lists available options.

After installation, start a fresh Codex task and invoke the installed skill, such
as `$investigate`, `$deck`, or `$create-deviceshifu`. Installed files do not establish
live Codex discovery, agent/model access, or complete workflow capability.

## Add, update, and uninstall

Installation is additive. Installing another item keeps existing managed content
unchanged. Installing a complete bundle after a partial install adds its missing
items, including subagents. Use `update` to replace already-installed content with
this checkout's version.

```sh
./skills update --mode skill --skill investigate --user
./skills uninstall --mode skill --agent repo_mapper --user
./skills status --mode skill --user

./skills update engineering --user --dry-run
./skills update engineering --user
./skills uninstall deck --user --dry-run
./skills uninstall deck --user
```

Individual updates/removals affect only the named managed items. Updating a partial
collection without selectors updates its installed selection; it does not expand it
to the full bundle. Full-bundle installs continue to track the whole collection.
Removing individual items makes the remaining installation partial. Status reports
installation mode and item versions, including mixed versions after selective updates.

`update` uses this checkout and never downloads a release. Every selected item must
already be installed; use `install` to add missing items. A collection uninstall
removes everything it owns, whether installed as a bundle or individually.

Commands affecting several collections preflight all of them before any writes.
Each collection then has its own transaction; a later runtime failure leaves earlier
successful operations applied and identifies them. `update all` requires each
collection to have an existing installation. Use individual commands for collections
that are not installed yet.

### Migrating from engineering 4.1.0

That version included create-deviceshifu. To install it independently, run:

```sh
./skills update engineering --user --dry-run
./skills update engineering --user
./skills install create-deviceshifu --user
```

Engineering backs up and removes its managed copy. If it restores an original
pre-bundle copy, move that copy aside before the standalone install. The standalone
installer refuses overlapping engineering ownership, even if the files match.
Use the same project scope or CODEX_HOME for both commands. If only the standalone
skill is wanted, uninstall engineering instead of updating it, then install the skill.

## Installation locations

Choose `--user` or `--project PATH` explicitly for every local operation.

| Scope | Skills | Custom agents |
| --- | --- | --- |
| `--user` | `~/.agents/skills/` | `$CODEX_HOME/agents/`, default `~/.codex/agents/` |
| `--project PATH` | `PATH/.agents/skills/` | `PATH/.codex/agents/` |

Global `AGENTS.md` is installed **only** by `install` or `update` with `--user`, including selective installations. It is not installed into project directories, and uninstall deliberately leaves it in place so it cannot remove user-wide instructions unexpectedly. Existing content is backed up before replacement.

```sh
./skills install all --project /absolute/path/to/existing-project
./skills update all --project /absolute/path/to/existing-project
./skills install deck --user --codex-home /absolute/path/to/custom-codex
```

`--codex-home` overrides the environment for a user installation; skills still go
under `~/.agents/skills/`. Use the same target for subsequent updates and uninstalls.
Installing the same skill names at both scopes may create duplicate discovery.
Your existing `config.toml` is left unchanged. For `install` and `update` with `--user`, the root command also installs this repository's `skillbundle/config/AGENTS.md` into `$CODEX_HOME/AGENTS.md` (default `~/.codex/AGENTS.md`). An existing different file is first copied to `$CODEX_HOME/skillbundle-backups/AGENTS-<unique>.md`; identical files are left untouched. `--dry-run` only previews this change. `--project`, `status`, and `uninstall` never modify the global file. If `AGENTS.override.md` exists, Codex uses that override instead.

## Conflicts, edits, and backups

The root command preserves the managers' existing policies:

| Situation | Engineering | Deck |
| --- | --- | --- |
| Conflicting unowned content | Refused; `--replace` backs up and replaces affected paths | Refused; rename the conflict or choose another scope |
| Managed local edits on update/uninstall | Backed up and replaced/removed | Refused unless `--backup-modified` is provided |
| Uninstall after replacing originals | Restores original pre-bundle content | Removes managed files; keeps unrelated files |
| Backup location | `.codex/skillbundle-backups/` | `.codex/deck-bundle/backups/` |

The standalone create-deviceshifu manager refuses unowned skill directories and
requires `--backup-modified` to replace or remove locally edited content. It owns
the entire skill directory, including extra files, and keeps complete backups in
`.codex/create-deviceshifu-bundle/backups/`. It installs no custom agents.

The `.codex` paths above follow the chosen scope or custom `CODEX_HOME`.
Engineering owns whole installed skill directories: extra files placed inside them
are included in backups and replaced on update. Keep durable customizations in this
repository. Deck tracks individual files and retains its recorded model policy.

After reviewing a conflict or local edit, the explicit commands are:

```sh
./skills install engineering --user --replace
./skills update deck --user --backup-modified
./skills install deck --user --model-policy /absolute/path/to/models.json
```

See the [deck model-policy example](bundles/deck/models.example.json). Collection-specific
flags also work with `all` and are forwarded only to the applicable manager; using
them with an incompatible collection is an error. Keep the backups printed by each
operation. Stop active bundle work before updates; backups and rollback on caught
errors do not make operations crash-atomic.

Removing the old skill folders from this repository does not uninstall older copies
elsewhere on your machine. The command only manages the selected bundles and their
recorded ownership. See the [engineering migration guide](bundles/engineering/docs/migration.zh-CN.md)
for existing managed v3.1 installations.

## Maintain this repository

```text
skills                 Root executable command
skillbundle/           Catalog, selection planning, and terminal UI
bundles.json           Collection registry
bundles/engineering/   Engineering sources, agents, tests, and docs
bundles/deck/          Deck sources, agents, assets, tests, and docs
bundles/create-deviceshifu/  Standalone deviceShifu skill, manager, and tests
tests/                Common command integration tests
docs/                 Design, import provenance, and current validation
```

Edit skills in their collection and run the checks in [CONTRIBUTING.md](CONTRIBUTING.md).
The original bundle management scripts stay inside each bundle; `./skills` provides
the common interface. Adding a collection requires a registry entry and a compatible
manager adapter.

- [Interactive installation design](docs/design/interactive-selective-installation.md)
- [Original consolidation design](docs/design/skill-monorepo.md)
- [Current validation and review](docs/validation.md)
- [Import provenance](docs/imports.json)
- [Engineering Chinese guide](bundles/engineering/README.zh-CN.md)
- [Deck Chinese guide](bundles/deck/README.zh-CN.md)

## Content provenance

The supplied archives are the source of the bundled content. No repository-wide
license has been assigned. The deck bundle includes four supplied reference images
with a redistribution notice; retain their [provenance](bundles/deck/skills/deck/assets/reference/PROVENANCE.json)
and the original bundle notice when maintaining this private collection.
