"""Install the root CLI's user-only Codex instructions without losing prior edits.

This is intentionally separate from the per-collection managers. Project installs
and uninstall never write global instructions.
"""
from __future__ import annotations

import os
from pathlib import Path
import tempfile
from uuid import uuid4


SOURCE = Path("skillbundle/config/AGENTS.md")


def destination(env: dict[str, str]) -> Path:
    home = Path(env["CODEX_HOME"]).expanduser().resolve() if env.get("CODEX_HOME") else Path.home() / ".codex"
    return home / "AGENTS.md"


def preflight(root: Path, env: dict[str, str]) -> str:
    source = root / SOURCE
    if not source.is_file() or source.is_symlink():
        raise ValueError(f"Missing or unsafe bundled AGENTS.md: {source}")
    target = destination(env)
    if target.parent.exists() and (target.parent.is_symlink() or not target.parent.is_dir()):
        raise ValueError(f"Unsafe Codex home: {target.parent}")
    if target.is_symlink() or (target.exists() and not target.is_file()):
        raise ValueError(f"Refusing to replace non-regular AGENTS.md: {target}")
    backups = target.parent / "skillbundle-backups"
    if backups.is_symlink() or (backups.exists() and not backups.is_dir()):
        raise ValueError(f"Unsafe AGENTS.md backup directory: {backups}")
    if target.exists():
        if target.read_bytes() == source.read_bytes():
            return f"already current: {target}"
        return f"back up existing file, then install: {target}"
    return f"install: {target}"


def install(root: Path, env: dict[str, str]) -> str:
    preflight(root, env)
    target = destination(env)
    content = (root / SOURCE).read_bytes()
    if target.exists() and target.read_bytes() == content:
        return f"unchanged: {target}"
    target.parent.mkdir(parents=True, exist_ok=True)
    backup = None
    if target.exists():
        backups = target.parent / "skillbundle-backups"
        backups.mkdir(parents=True, exist_ok=True)
        backup = backups / f"AGENTS-{uuid4().hex}.md"
        # Restrictive permissions: earlier user instructions may be private.
        data = target.read_bytes()
        descriptor = os.open(backup, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(data)
    tmp = None
    try:
        with tempfile.NamedTemporaryFile(mode="wb", prefix=".AGENTS.", suffix=".tmp",
                                         dir=target.parent, delete=False) as stream:
            tmp = Path(stream.name)
            stream.write(content)
        # Atomic replacement. Never edit the backup or an AGENTS.md symlink target.
        if target.is_symlink():
            raise ValueError(f"AGENTS.md became a symlink: {target}")
        os.replace(tmp, target)
    finally:
        if tmp is not None:
            tmp.unlink(missing_ok=True)
    suffix = f" (previous version backed up at {backup})" if backup else ""
    return f"installed: {target}{suffix}"
