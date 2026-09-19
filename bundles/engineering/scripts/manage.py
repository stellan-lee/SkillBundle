#!/usr/bin/env python3
"""Offline SkillBundle manager: install / update / status / uninstall.

Python 3.11+, standard library only. Never edits config.toml or AGENTS.md.
The installed copy supports status/uninstall without the release directory.
"""
from __future__ import annotations

import sys
if sys.version_info < (3, 11):
    raise SystemExit('Python 3.11 or later is required.')

import argparse
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import tomllib
import uuid

BASE_ROLES = (
    'behavior_verifier', 'code_reviewer', 'contract_analyst', 'designer',
    'docs_checker', 'flow_tracer', 'implementer', 'repo_mapper',
    'scope_guard', 'test_author',
)
DEEP_ROLES = tuple(name + '_deep' for name in BASE_ROLES if name not in ('repo_mapper', 'docs_checker'))
ROLES = BASE_ROLES + DEEP_ROLES
WORKFLOW_SKILLS = ('investigate', 'deliver-pr')
SKILLS = WORKFLOW_SKILLS
# Recognize old ownership for retirement; never include these in a new payload.
RETIRED_SKILLS = ('create-deviceshifu',)
BUNDLE = 'skillbundle'
SCHEMA = 4


def reject_links(path: Path) -> None:
    """Reject links beneath an explicitly resolved installation anchor."""
    for entry in (path, *path.parents):
        if entry.is_symlink():
            raise ValueError(f'Refusing symlinked managed path: {entry}')


@dataclass(frozen=True)
class Snapshot:
    kind: str
    files: dict[str, bytes]
    modes: dict[str, int]

    def digest(self) -> str:
        h = hashlib.sha256(self.kind.encode())
        for key in sorted(self.modes):
            h.update(json.dumps([key, self.modes[key]], ensure_ascii=False).encode())
            h.update(b'\0')
            if key in self.files:
                h.update(self.files[key])
            h.update(b'\0')
        return h.hexdigest()


def snapshot(path: Path) -> Snapshot | None:
    reject_links(path)
    if not path.exists():
        return None
    mode = stat.S_IMODE(path.stat().st_mode)
    if path.is_file():
        return Snapshot('file', {'': path.read_bytes()}, {'': mode})
    if not path.is_dir():
        raise ValueError(f'Unsupported special file: {path}')
    files: dict[str, bytes] = {}
    modes = {'': mode}
    for entry in sorted(path.rglob('*')):
        reject_links(entry)
        rel = entry.relative_to(path).as_posix()
        if entry.is_file():
            files[rel] = entry.read_bytes()
        elif not entry.is_dir():
            raise ValueError(f'Unsupported special file: {entry}')
        modes[rel] = stat.S_IMODE(entry.stat().st_mode)
    return Snapshot('dir', files, modes)


def fingerprint(data: Snapshot | None) -> str | None:
    return data.digest() if data is not None else None


def file_snapshot(data: bytes, mode: int = 0o644) -> Snapshot:
    return Snapshot('file', {'': data}, {'': mode})


def json_snapshot(data: dict) -> Snapshot:
    return file_snapshot((json.dumps(data, indent=2, ensure_ascii=False) + '\n').encode(), 0o600)


def write_snapshot(path: Path, data: Snapshot) -> None:
    """Write to an absent staging or backup path. Caller validates the parent."""
    reject_links(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if data.kind == 'file':
        path.write_bytes(data.files[''])
        path.chmod(data.modes[''])
        return
    path.mkdir()
    for rel in sorted(data.modes, key=lambda x: (x.count('/'), x)):
        if rel and rel not in data.files:
            (path / rel).mkdir(parents=True, exist_ok=True)
    for rel, content in data.files.items():
        target = path / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)
        target.chmod(data.modes[rel])
    for rel in sorted(data.modes, key=lambda x: (x.count('/'), x), reverse=True):
        if rel not in data.files:
            (path / rel).chmod(data.modes[rel])


def remove_path(path: Path) -> None:
    reject_links(path)
    if path.is_dir():
        # Validate children before rmtree; never follow a replaced symlink.
        snapshot(path)
        shutil.rmtree(path)
    elif path.exists():
        path.unlink()


def apply_snapshot(path: Path, data: Snapshot | None) -> None:
    """Replace one managed item, using a same-filesystem staged payload."""
    reject_links(path)
    if data is None:
        remove_path(path)
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name('.' + path.name + '.skillbundle-' + uuid.uuid4().hex)
    try:
        write_snapshot(temp, data)
        remove_path(path)
        temp.replace(path)
    finally:
        if temp.exists() or temp.is_symlink():
            remove_path(temp)


@dataclass(frozen=True)
class Layout:
    codex: Path
    skills: Path

    @property
    def state(self) -> Path:
        return self.codex / 'skillbundle/state.json'

    @property
    def backup_root(self) -> Path:
        return self.codex / 'skillbundle-backups'

    @property
    def legacy_state(self) -> Path:
        return self.codex / 'skillbundle-v3-state.json'

    def slots(self) -> dict[str, Path]:
        return {
            **{'skill:' + n: self.skills / n for n in SKILLS + RETIRED_SKILLS},
            **{'agent:' + n: self.codex / 'agents' / (n + '.toml') for n in ROLES},
            'manager': self.codex / 'skillbundle/manage.py',
            'version': self.codex / 'skillbundle/VERSION',
            'legacy-support': self.codex / 'skillbundle-v3',
        }


def layout_for(home: Path, repo: Path | None = None, codex_home: Path | None = None) -> Layout:
    # Resolve the selected anchor itself (e.g. macOS /var -> /private/var).
    # Links inside managed paths are still refused.
    home = home.expanduser().resolve()
    if repo is not None:
        repo = repo.expanduser().resolve()
        if not repo.is_dir():
            raise ValueError('--repo must select an existing project root directory')
        return Layout(repo / '.codex', repo / '.agents/skills')
    codex = codex_home.expanduser().resolve() if codex_home else home / '.codex'
    return Layout(codex, home / '.agents/skills')


def load_json(path: Path) -> dict | None:
    reject_links(path)
    if not path.exists():
        return None
    if not path.is_file():
        raise ValueError(f'Expected state file, found another type: {path}')
    value = json.loads(path.read_text(encoding='utf-8'))
    if not isinstance(value, dict):
        raise ValueError(f'Invalid state object: {path}')
    return value


def valid_digest(value: object) -> bool:
    return isinstance(value, str) and re.fullmatch(r'[0-9a-f]{64}', value) is not None


def read_origin(layout: Layout, origin: dict | None) -> Snapshot | None:
    if origin is None:
        return None
    if not isinstance(origin, dict) or not isinstance(origin.get('path'), str):
        raise ValueError('Invalid original-file restore metadata')
    path = Path(origin['path'])
    if not path.is_absolute() or '..' in path.parts:
        raise ValueError('Original restore path is not a safe absolute path')
    roots = (layout.backup_root, layout.codex / 'skillbundle-v3-backups')
    if not any(path != root and path.is_relative_to(root) for root in roots):
        raise ValueError(f'Refusing original restore path outside bundle backups: {path}')
    data = snapshot(path)
    if data is None:
        raise ValueError(f'Original backup is missing; refusing to discard recovery data: {path}')
    if not valid_digest(origin.get('digest')) or data.digest() != origin['digest']:
        raise ValueError(f'Original backup changed; refusing unverified restoration: {path}')
    return data


def load_installation(layout: Layout) -> tuple[dict | None, bool]:
    """Read validated v4 ownership, or import v3.1 ownership without executing old code."""
    slots = layout.slots()
    current = load_json(layout.state)
    if current is not None:
        if layout.legacy_state.exists():
            raise ValueError('Both v4 and v3 state files exist; resolve ownership before changing files.')
        if current.get('schema') != SCHEMA or current.get('bundle') != BUNDLE:
            raise ValueError('Unsupported or unrelated installation state')
        if current.get('target') != {'codex': str(layout.codex), 'skills': str(layout.skills)}:
            raise ValueError('Installation state belongs to a different target; refusing to follow its paths')
        managed = current.get('managed')
        if not isinstance(managed, dict):
            raise ValueError('Invalid managed-item table')
        for key, entry in managed.items():
            if key not in slots or key == 'legacy-support' or not isinstance(entry, dict):
                raise ValueError(f'Unknown managed item: {key}')
            if entry.get('destination') != str(slots[key]) or not valid_digest(entry.get('digest')):
                raise ValueError(f'Invalid managed destination or digest: {key}')
            read_origin(layout, entry.get('origin'))
        if current.get('installation_mode', 'full') not in ('full', 'selected'):
            raise ValueError('Invalid installation mode')
        versions = current.get('item_versions', {})
        if not isinstance(versions, dict) or any(k not in managed or not isinstance(v, str) for k, v in versions.items()):
            raise ValueError('Invalid item source versions')
        return current, False
    old = load_json(layout.legacy_state)
    if old is None:
        return None, False
    if old.get('schema') != 1 or not str(old.get('bundle_version', '')).startswith('3.1'):
        raise ValueError('Automatic migration requires a recognized v3.1 state file')
    labels = {
        **{'skill-' + n: 'skill:' + n for n in SKILLS},
        **{'agent-' + n: 'agent:' + n for n in BASE_ROLES},
        'support': 'legacy-support',
    }
    origin_map = old.get('origin_restore', {})
    if not isinstance(origin_map, dict) or not isinstance(old.get('managed'), list):
        raise ValueError('Malformed v3.1 install state')
    converted = {}
    seen_paths = set()
    for entry in old['managed']:
        if not isinstance(entry, dict) or entry.get('label') not in labels:
            raise ValueError('Unrecognized v3.1 managed item')
        key = labels[entry['label']]
        dest = str(slots[key])
        if key in converted or entry.get('destination') != dest:
            raise ValueError('v3.1 state contains duplicate or out-of-target paths')
        origin = None
        if dest in origin_map:
            path = Path(origin_map[dest])
            if not path.is_absolute() or '..' in path.parts or path == layout.codex / 'skillbundle-v3-backups' or not path.is_relative_to(layout.codex / 'skillbundle-v3-backups'):
                raise ValueError('v3.1 origin points outside its backup directory')
            data = snapshot(path)
            if data is None:
                raise ValueError(f'v3.1 original backup missing: {path}')
            origin = {'path': str(path), 'digest': data.digest()}
            read_origin(layout, origin)
        converted[key] = {'destination': dest, 'origin': origin, 'digest': None}
        seen_paths.add(dest)
    if set(converted) != set(labels.values()) or set(origin_map) - seen_paths:
        raise ValueError('Incomplete or unexpected v3.1 ownership; refusing unsafe migration')
    return {'version': old['bundle_version'], 'managed': converted}, True


def package_payload(source: Path) -> tuple[str, dict[str, Snapshot]]:
    source = source.resolve()
    if not (source / 'skills').is_dir() or not (source / 'subagents').is_dir():
        raise ValueError('Install/update must run from a complete newly extracted release, not the installed manager.')
    version = (source / 'VERSION').read_text().strip()
    if re.fullmatch(r'4\.\d+\.\d+', version) is None:
        raise ValueError('Invalid v4 release VERSION')
    files = list((source / 'subagents').glob('*.toml'))
    if {p.stem for p in files} != set(ROLES):
        raise ValueError('Release is missing or adds unexpected native role files')
    payload: dict[str, Snapshot] = {}
    for name in SKILLS:
        folder = source / 'skills' / name
        text = (folder / 'SKILL.md').read_text(encoding='utf-8')
        if not text.startswith('---\n') or f'\nname: {name}\n' not in text:
            raise ValueError(f'Invalid skill metadata: {name}')
        data = snapshot(folder)
        if data is None:
            raise ValueError(f'Missing skill: {name}')
        payload['skill:' + name] = data
    for path in files:
        data = tomllib.loads(path.read_text(encoding='utf-8'))
        if data.get('name') != path.stem or not all(isinstance(data.get(k), str) and data[k].strip() for k in ('description', 'developer_instructions', 'model', 'model_reasoning_effort')):
            raise ValueError(f'Invalid native role metadata: {path.name}')
        if data.get('agents', {}).get('enabled') is not False:
            raise ValueError(f'Nested delegation must be disabled: {path.name}')
        payload['agent:' + path.stem] = snapshot(path)  # type: ignore[assignment]
    manager = snapshot(source / 'scripts/manage.py')
    if manager is None:
        raise ValueError('Missing management script')
    payload['manager'] = manager
    payload['version'] = file_snapshot((version + '\n').encode())
    return version, payload


def config_warnings(layout: Layout, home: Path) -> list[str]:
    warnings = []
    paths = {home.expanduser().resolve() / '.codex/config.toml', layout.codex / 'config.toml'}
    if os.environ.get('CODEX_HOME'):
        paths.add(Path(os.environ['CODEX_HOME']).expanduser().resolve() / 'config.toml')
    for path in sorted(paths):
        if not path.is_file():
            continue
        try:
            cfg = tomllib.loads(path.read_text(encoding='utf-8'))
            agents = cfg.get('agents', {})
            if agents.get('enabled') is False:
                warnings.append(f'{path}: agents.enabled=false; delegation is disabled in this file.')
            if cfg.get('features', {}).get('multi_agent') is False:
                warnings.append(f'{path}: legacy multi_agent=false is present; check client compatibility.')
            overlapping = set(agents) & set(ROLES)
            if overlapping:
                warnings.append(f'{path}: legacy role declarations may conflict: {sorted(overlapping)}')
            disabled = [s.get('path') for s in cfg.get('skills', {}).get('config', []) if isinstance(s, dict) and s.get('enabled') is False]
            for disabled_path in disabled:
                if isinstance(disabled_path, str) and any(n in Path(disabled_path).parts for n in SKILLS):
                    warnings.append(f'{path}: contains a disabled workflow skill: {disabled_path}')
        except (OSError, ValueError, AttributeError, TypeError) as exc:
            warnings.append(f'Could not inspect {path}: {exc}')
    return warnings


@contextmanager
def installation_lock(layout: Layout):
    path = layout.codex / 'skillbundle.lock'
    reject_links(path)
    layout.codex.mkdir(parents=True, exist_ok=True)
    try:
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError as exc:
        raise ValueError(f'Another operation or stale lock exists: {path}. Verify no manager is running before removing a stale lock.') from exc
    try:
        with os.fdopen(fd, 'w') as stream:
            stream.write(f'pid={os.getpid()}\n')
        yield
    finally:
        path.unlink(missing_ok=True)


def transact(layout: Layout, action: str, desired: dict[str, tuple[Path, Snapshot | None]],
             before: dict[str, Snapshot | None], backup: Path) -> None:
    """Backup before mutation; roll back caught failures, including a failed state write.

This is not a filesystem-wide atomic commit and cannot guarantee crash recovery.
A durable restore-map is saved BEFORE applying changes. Concurrent external edits
are detected before replacement; run with active bundle workflows stopped.
"""
    reject_links(backup)
    backup.mkdir(parents=True, mode=0o700, exist_ok=True)
    backup.chmod(0o700)
    restore = []
    for key, (dest, _) in desired.items():
        prior = before[key]
        saved = backup / 'objects' / key.replace(':', '-')
        if prior is not None:
            write_snapshot(saved, prior)
        restore.append({'destination': str(dest), 'saved': str(saved) if prior is not None else None,
                        'digest': fingerprint(prior)})
    manifest = {'action': action, 'status': 'PREPARED', 'restore': restore}
    manifest_path = backup / 'restore-map.json'
    manifest_path.write_text(json.dumps(manifest, indent=2) + '\n')
    manifest_path.chmod(0o600)
    attempted: list[str] = []
    try:
        for key, (dest, data) in desired.items():
            if fingerprint(data) == fingerprint(before[key]):
                continue
            if fingerprint(snapshot(dest)) != fingerprint(before[key]):
                raise ValueError(f'Concurrent edit detected; refusing to replace {dest}')
            attempted.append(key)
            apply_snapshot(dest, data)
        manifest['status'] = 'COMMITTED'
        manifest_path.write_text(json.dumps(manifest, indent=2) + '\n')
    except BaseException as exc:
        failures = []
        for key in reversed(attempted):
            try:
                apply_snapshot(desired[key][0], before[key])
            except BaseException as rollback_exc:
                failures.append(f'{desired[key][0]}: {rollback_exc}')
        manifest['status'] = 'ROLLBACK_INCOMPLETE' if failures else 'ROLLED_BACK'
        manifest['rollback_errors'] = failures
        try:
            manifest_path.write_text(json.dumps(manifest, indent=2) + '\n')
        except OSError:
            pass
        if failures:
            raise RuntimeError(f'Operation failed ({exc}); rollback needs manual recovery from {manifest_path}: {failures}') from exc
        raise


def selection_keys(skills=(), agents=()) -> set[str]:
    keys = {'skill:' + name for name in skills} | {'agent:' + name for name in agents}
    allowed = {'skill:' + name for name in SKILLS} | {'agent:' + name for name in ROLES}
    if keys - allowed:
        raise ValueError(f'Unknown selected items: {sorted(keys - allowed)}')
    return keys


def build_operation(action: str, *, source: Path, layout: Layout, replace: bool,
                    dry_run: bool, home: Path, selected: set[str] | None = None) -> tuple[dict, dict, dict, Path | None]:
    state, legacy = load_installation(layout)
    owned = state['managed'] if state else {}
    if selected and legacy:
        raise ValueError('Selective operations require full bundle migration from v3.1 first.')
    if selected and action in ('update', 'uninstall') and selected - owned.keys():
        raise ValueError(f'Selected items are not installed: {sorted(selected - owned.keys())}')
    mode = state.get('installation_mode', 'full') if state else 'selected'
    if action == 'install' and not selected:
        mode = 'full'
    if action == 'uninstall' and selected:
        mode = 'selected'
    slots = layout.slots()
    warnings = config_warnings(layout, home)
    result = {'action': action, 'status': 'DRY_RUN' if dry_run else action.upper(),
              'config_modified': False, 'agents_md_modified': False,
              'migrating_from_v3_1': legacy, 'changes': [], 'backup': None, 'warnings': warnings}
    if action == 'update' and state is None:
        raise ValueError('No managed installation found. Use install --user or install --repo first; update will not claim unrelated files.')
    if action == 'uninstall' and state is None:
        result['status'] = 'NOT_INSTALLED'
        return result, {}, {}, None
    if action == 'uninstall' and legacy:
        raise ValueError('Use the v3.1 manager to uninstall v3.1, or update to v4 first. This command will not guess old ownership.')
    if action in ('install', 'update') and state is None and (layout.codex / 'skillbundle-v3').exists():
        raise ValueError('Legacy support directory exists without a v3.1 state. Uninstall the legacy bundle with its own manager before v4 installation.')
    if action == 'uninstall':
        version, payload = state['version'], {}
    else:
        version, payload = package_payload(source)
    if selected:
        payload = {k: v for k, v in payload.items() if k in selected or k in ('manager', 'version')}
    elif action == 'update' and mode == 'selected':
        payload = {k: v for k, v in payload.items() if k in owned}
    if action == 'update' and not selected and not any(':' in key for key in payload):
        # Retiring the final runtime item also releases management metadata.
        # The normal removal path restores any originals before dropping state.
        payload = {}
    result['bundle_version'] = version
    result['installation_mode'] = mode
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ') + '-' + uuid.uuid4().hex[:10]
    backup = layout.backup_root / (action + '-' + stamp)
    desired: dict[str, tuple[Path, Snapshot | None]] = {}
    new_managed = dict(owned)
    item_versions = {k: state.get('item_versions', {}).get(k, state['version']) for k in owned} if state else {}
    before: dict[str, Snapshot | None] = {}
    # Existing ownership can be retired, but never follow arbitrary manifest paths.
    if action == 'uninstall':
        keys = [k for k in owned if not selected or k in selected]
        remaining = set(owned) - set(keys) - {'manager', 'version'}
        if not remaining:
            keys = list(owned)
    elif selected:
        keys = list(payload)
    else:
        # Implicit updates reconcile retired ownership even for partial installs.
        # Payload filtering above prevents expanding their installed selection.
        keys = list(dict.fromkeys([*payload, *owned]))
    for key in keys:
        dest = slots[key]
        prior = snapshot(dest)
        before[key] = prior
        previous_entry = owned.get(key)
        if action == 'install' and previous_entry is not None and not legacy and key not in ('manager', 'version'):
            # Additive install preserves managed files, including local edits.
            continue
        origin = previous_entry.get('origin') if previous_entry else None
        origin_data = read_origin(layout, origin)
        if key not in payload:
            new_managed.pop(key, None)
            item_versions.pop(key, None)
            data = origin_data
            op = 'RESTORE_ORIGINAL' if origin_data is not None else 'REMOVE'
        else:
            data = payload[key]
            differing = fingerprint(data) != fingerprint(prior)
            if prior is not None and differing and key not in owned and not replace:
                raise ValueError(f'Conflicting existing path: {dest}. Use --replace to back up and replace this exact bundle path.')
            if previous_entry is None and prior is not None:
                # Preserve even an identical unowned pre-install file on uninstall.
                saved = backup / 'objects' / key.replace(':', '-')
                origin = {'path': str(saved), 'digest': prior.digest()}
            elif legacy and origin_data is not None:
                # Copy old origins into v4 backup ownership; do not depend on deleting v3 backups later.
                saved_origin = backup / 'origins' / key.replace(':', '-')
                origin = {'path': str(saved_origin), 'digest': origin_data.digest()}
            new_managed[key] = {'destination': str(dest), 'digest': data.digest(), 'origin': origin}
            item_versions[key] = version
            op = 'WRITE'
        desired[key] = (dest, data)
        if fingerprint(prior) != fingerprint(data):
            result['changes'].append({'path': str(dest), 'operation': op,
                                      'local_changes_backed_up': bool(previous_entry and prior and (legacy or previous_entry.get('digest') != prior.digest()))})
    if legacy:
        key = 'legacy-state'
        before[key] = snapshot(layout.legacy_state)
        desired[key] = (layout.legacy_state, None)
        result['changes'].append({'path': str(layout.legacy_state), 'operation': 'REMOVE'})
    old_state_snapshot = snapshot(layout.state)
    before['state'] = old_state_snapshot
    if not new_managed:
        new_state_snapshot = None
    else:
        new_state = {'schema': SCHEMA, 'bundle': BUNDLE, 'version': version,
                     'target': {'codex': str(layout.codex), 'skills': str(layout.skills)},
                     'managed': new_managed, 'installation_mode': mode,
                     'item_versions': item_versions}
        new_state_snapshot = json_snapshot(new_state)
    desired['state'] = (layout.state, new_state_snapshot)
    if fingerprint(old_state_snapshot) != fingerprint(new_state_snapshot):
        result['changes'].append({'path': str(layout.state), 'operation': 'REMOVE' if new_state_snapshot is None else 'WRITE_STATE'})
    if not result['changes']:
        result['status'] = 'NO_CHANGE'
        return result, {}, {}, None
    result['backup'] = str(backup)
    # Store origin payloads separately; they are not managed destinations or runtime files.
    result['_copied_origins'] = {
        str(backup / 'origins' / key.replace(':', '-')): read_origin(layout, entry.get('origin'))
        for key, entry in owned.items() if legacy and key in payload and entry.get('origin') is not None
    }
    return result, desired, before, backup


def status(layout: Layout, home: Path, selected: set[str] | None = None) -> dict:
    state, legacy = load_installation(layout)
    if state is None:
        return {'status': 'NOT_INSTALLED', 'warnings': config_warnings(layout, home)}
    rows = []
    for key, entry in state['managed'].items():
        if selected and key not in selected:
            continue
        data = snapshot(Path(entry['destination']))
        observed = 'MISSING' if data is None else ('LEGACY' if legacy else ('OK' if data.digest() == entry['digest'] else 'MODIFIED'))
        row = {'item': key, 'path': entry['destination'], 'status': observed, 'version': state.get('item_versions', {}).get(key, state['version'])}
        if key.startswith('agent:') and data is not None and data.kind == 'file':
            try:
                cfg = tomllib.loads(data.files[''].decode())
                row['configured_model'] = cfg.get('model', '(inherited)')
                row['configured_effort'] = cfg.get('model_reasoning_effort', '(inherited)')
            except (ValueError, UnicodeError):
                row['status'] = 'INVALID_TOML'
        rows.append(row)
    return {'status': 'INSTALLED', 'bundle_version': state['version'], 'legacy_v3_1': legacy, 'installation_mode': state.get('installation_mode', 'full'),
            'items': rows, 'warnings': config_warnings(layout, home),
            'note': 'Configured files only; this does not verify live Codex discovery, effective settings or model access.'}


def run(action: str, *, source: Path, home: Path, repo: Path | None = None,
        codex_home: Path | None = None, replace: bool = False, dry_run: bool = False, skills=(), agents=()) -> dict:
    selected = selection_keys(skills, agents)
    layout = layout_for(home, repo, codex_home)
    if action == 'status':
        return status(layout, home, selected)
    if action not in ('install', 'update', 'uninstall'):
        raise ValueError(f'Unknown operation: {action}')
    def execute() -> dict:
        result, desired, before, backup = build_operation(action, source=source, layout=layout,
                                                        replace=replace, dry_run=dry_run, home=home, selected=selected)
        copied_origins = result.pop('_copied_origins', {})
        if desired and not dry_run:
            assert backup is not None
            # Origin copies must succeed before touching any installation files.
            reject_links(backup)
            backup.mkdir(parents=True, mode=0o700, exist_ok=True)
            backup.chmod(0o700)
            for path, data in copied_origins.items():
                assert data is not None
                write_snapshot(Path(path), data)
            transact(layout, action, desired, before, backup)
            if not layout.state.exists():
                try:
                    (layout.codex / 'skillbundle').rmdir()
                except OSError:
                    pass  # Leave any unrelated files in the management directory.
        result['note'] = 'Backups are retained. Start a fresh Codex task after install/update. No live Codex session was tested.'
        return result
    if dry_run:
        return execute()
    # A no-installation uninstall must not create a directory merely to obtain a lock.
    if action == 'uninstall' and not selected and not layout.state.exists() and not layout.legacy_state.exists():
        return {'action': action, 'status': 'NOT_INSTALLED', 'changes': []}
    with installation_lock(layout):
        return execute()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('install', 'update', 'status', 'uninstall'))
    targets = parser.add_mutually_exclusive_group(required=True)
    targets.add_argument('--user', action='store_true', help='Use personal Codex and skill directories')
    targets.add_argument('--repo', type=Path, help='Use this existing project root instead of personal directories')
    parser.add_argument('--replace', action='store_true', help='Back up and replace conflicting paths during install or new-role adoption')
    parser.add_argument('--dry-run', action='store_true', help='Inspect planned changes without filesystem writes')
    parser.add_argument('--skill', action='append', default=[])
    parser.add_argument('--agent', action='append', default=[])
    args = parser.parse_args()
    home = Path.home()
    codex_home = Path(os.environ['CODEX_HOME']) if os.environ.get('CODEX_HOME') else None
    try:
        result = run(args.action, source=Path(__file__).resolve().parents[1], home=home,
                     repo=args.repo, codex_home=codex_home, replace=args.replace, dry_run=args.dry_run, skills=args.skill, agents=args.agent)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0
    except (OSError, ValueError, RuntimeError, KeyError, TypeError) as exc:
        print(f'SkillBundle error: {exc}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
