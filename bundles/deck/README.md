# Codex Deck Bundle 1.2.0

A local **two-skill + four-subagent** bundle for creating and revising customer presentations.
References, profiles, optional components and deterministic helper scripts all live inside `skills/deck/`; there is no background service or separate orchestration framework.

**Start here:** [中文安装与使用](README.zh-CN.md). See [tested capabilities and limits](TEST_REPORT.md).

Python 3.11+ is required for the installer. Use a Codex version supporting standalone custom agent TOML files. No credentials, fonts, Node modules or browser binaries are bundled.

```bash
python3 scripts/manage.py install --user --dry-run
python3 scripts/manage.py install --user
```

Then explicitly invoke `$deck` or `$deck-review` in Codex. Installation does not run Codex, install dependencies, edit `config.toml`, or replace `AGENTS.md`.

This private bundle includes four user-supplied reference slide images; do not redistribute them or place them in unrelated customer output. Generic defaults do not depend on their branding or numbers.

## Select individual items

From the repository root, `./skills install` offers Bundle and Skill modes.
The same selection can be made directly:

```sh
./skills install --mode skill --skill deck-review --user
./skills install --mode skill --agent deck_visual_reviewer --user
./skills update --mode skill --skill deck-review --user
./skills uninstall --mode skill --agent deck_visual_reviewer --user
```

No other skills or subagents are installed implicitly. Installing the full deck
bundle later adds missing items and preserves already-managed content. Use update
to refresh existing items; updates to a partial collection keep its installed
selection. Item versions and retained agent model policy remain distinct from the
latest checkout version. Local modifications on update/removal still require
`--backup-modified`. See [current validation](../../docs/validation.md); the supplied
TEST_REPORT describes the original release.

## Default model policy in 1.2.0

Deck agents now install with explicit GPT-6.1 Sol defaults instead of inheriting the parent model: source analysis uses medium reasoning; experience building, data modeling, and visual review use high reasoning. `--model-policy` remains an override and is merged onto those defaults. This does not change the user's global/main model, and actual runtime access still depends on the local Codex account and client.
