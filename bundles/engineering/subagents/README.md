# Native custom agents

The ten base roles define distinct responsibilities. Eight `_deep` variants use the same role instructions and sandbox defaults with a higher-capability/effort configuration. Select a variant instead of its base; do not run it as an additional gate.

Files are installed directly to the personal or project `.codex/agents/` discovery directory. No per-role config.toml references, runtime Python helper or custom registry is needed for the current documented local Codex format. Model and effort belong in these TOML files, not in the workflow skills. The selected role file takes precedence over spawn model/effort values.

Edit native TOML files to customize models, then start a fresh task and verify the actual settings. Updates replace managed roles after backup, including local edits: retain custom choices in your release source or reapply them after update. An unavailable model is a runtime limitation, not permission to silently replace an independent gate. The installer does not change the main model or account access.

Source and runtime caveats are recorded in [sources.md](../docs/sources.md).
