# create-deviceshifu

An independently installable skill for creating, converting, or modifying a
Shifu-integrated device adapter. It bundles no custom agents and has no hard
dependency on the engineering/deck collections. When compatible engineering agents
are already installed, the skill can reuse them for bounded implementation, contract
analysis, and independent review.

From the repository root, with Python 3.11+:

```sh
./skills install create-deviceshifu --user --dry-run
./skills install create-deviceshifu --user
./skills status create-deviceshifu --user
./skills update create-deviceshifu --user
./skills uninstall create-deviceshifu --user
```

For a project, replace `--user` with `--project /absolute/project/path`.
User skills go to `~/.agents/skills/create-deviceshifu`; management state and backups
use `$CODEX_HOME/create-deviceshifu-bundle` (default `~/.codex`). Project installs
use the project's `.agents/skills` and `.codex`. `--codex-home PATH` overrides the
user management location. The manager installs no agents or dependencies and does
not edit `config.toml` or `AGENTS.md`.

Start a fresh task and invoke `$create-deviceshifu` explicitly. See the
[skill](skills/create-deviceshifu/SKILL.md),
[Chinese guide](skills/create-deviceshifu/README.zh-CN.md), and
[evaluation cases](skills/create-deviceshifu/EVALS.md).

## Interactive and individual selection

This skill also appears in Skill mode when running `./skills install` from the
repository root. Select it alone or alongside skills/subagents from other collections.
The equivalent direct command is:

```sh
./skills install --mode skill --skill create-deviceshifu --user
```

Both entry points share the same ownership and backups. Repeat installs preserve
already-managed content; use update to refresh it. This collection has no standalone
subagents. Version 1.2.0 adds optional engineering companion roles without silently
installing them; the selection preview reports missing companions.

## Existing engineering 4.1.0 installation

Update engineering first, then install this collection, using the same scope:

```sh
./skills update engineering --user --dry-run
./skills update engineering --user
./skills install create-deviceshifu --user
```

Engineering backs up and retires its old managed copy. If it restores a pre-bundle
original, move that original aside before installing. To remove engineering
entirely, use its uninstall command instead of update. The standalone manager will
not take ownership while engineering still records this skill, even if its directory
is missing or identical. Fresh installations need only the standalone command.

## Ownership and recovery

Unowned skill directories are refused. Updates and uninstalls refuse local edits
or missing content unless `--backup-modified` is supplied after reviewing changes.
The entire directory is managed, including extra files and empty directories.
Complete backups are retained under `create-deviceshifu-bundle/backups/`; each
operation prints its backup path. Backups include previous skill content and state.
Caught write failures restore the previous content. This is not crash-atomic;
stop active skill work and avoid concurrent cross-collection operations.

The collection manager can also be run directly from this checkout:
`python3 bundles/create-deviceshifu/scripts/manage.py install --user`.
Keep the checkout for later management commands.

## Validation

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s bundles/create-deviceshifu/tests -v
```

See [repository validation](../../docs/validation.md) for actual checks and limits.
Installer tests do not establish live device connectivity or Codex discovery.
