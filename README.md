# SkillBundle

Maintain and install engineering, presentation, and deviceShifu skills from one repository.

The root `skills` command manages three collections independently or together. Each
collection includes its skills, supporting resources, and management tools. Only
engineering and deck install custom agents.

| Collection | Version | Skills | Custom agents |
| --- | --- | --- | --- |
| [engineering](bundles/engineering/README.md) | 4.2.0 | `investigate`, `deliver-pr` | 18 |
| [deck](bundles/deck/README.md) | 1.0.0 | `deck`, `deck-review` | 4 |
| [create-deviceshifu](bundles/create-deviceshifu/README.md) | 1.0.0 | `create-deviceshifu` | 0 |

## Quick start

Requires **Python 3.11+**. Run these commands from this checkout:

```sh
./skills list
./skills install create-deviceshifu --user
./skills install engineering --user --dry-run
./skills install engineering --user
./skills install deck --user
```

Each install command selects only that collection. To install just the deviceShifu
skill, use `./skills install create-deviceshifu --user`.

Use `all` to manage all collections, for example on a fresh machine:

```sh
./skills install all --user
./skills status all --user
```

Use `python3 skills ...` if direct execution is unavailable. From another directory,
invoke the script by its absolute path. `./skills --help` lists all options.

The installer copies local files; it needs no network or third-party Python packages.
The deck helpers have [separate optional dependencies](bundles/deck/skills/deck/scripts/README.md).
Start a fresh Codex task after installation, then invoke `$investigate`, `$deliver-pr`,
`$create-deviceshifu`, `$deck`, or `$deck-review` as appropriate. Installing files
does not verify runtime agent discovery or model access.

## Update and uninstall

After pulling the desired repository revision, update the local installation:

```sh
./skills update engineering --user --dry-run
./skills update engineering --user
./skills update deck --user
./skills update create-deviceshifu --user
./skills status all --user
```

`update` uses this checkout, never downloads a release, and requires an existing
managed installation. Existing installs made by the supplied bundle managers remain
compatible. Use `install` for a collection that is not installed yet.

```sh
./skills uninstall deck --user --dry-run
./skills uninstall deck --user
```

For `all`, every selected bundle must support the requested operation in its current
state. For example, if only engineering is installed, install deck separately rather
than using `install all`. Commands that change `all` preview every manager first and
stop if any preview fails. Once writes start, each bundle has its own transaction;
a later failure leaves earlier successful operations applied and reports them.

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

```sh
./skills install all --project /absolute/path/to/existing-project
./skills update all --project /absolute/path/to/existing-project
./skills install deck --user --codex-home /absolute/path/to/custom-codex
```

`--codex-home` overrides the environment for a user installation; skills still go
under `~/.agents/skills/`. Use the same target for subsequent updates and uninstalls.
Installing the same skill names at both scopes may create duplicate discovery.
Your existing `config.toml` and `AGENTS.md` are left unchanged.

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

- [Approved design](docs/design/skill-monorepo.md)
- [Current validation and review](docs/validation.md)
- [Import provenance](docs/imports.json)
- [Engineering Chinese guide](bundles/engineering/README.zh-CN.md)
- [Deck Chinese guide](bundles/deck/README.zh-CN.md)

## Content provenance

The supplied archives are the source of the bundled content. No repository-wide
license has been assigned. The deck bundle includes four supplied reference images
with a redistribution notice; retain their [provenance](bundles/deck/skills/deck/assets/reference/PROVENANCE.json)
and the original bundle notice when maintaining this private collection.
