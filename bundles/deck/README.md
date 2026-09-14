# Codex Deck Bundle 1.0.0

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
