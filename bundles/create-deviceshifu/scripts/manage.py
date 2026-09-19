#!/usr/bin/env python3
"""Manage the standalone create-deviceshifu skill with Python 3.11+.

Backs up complete skill directories; never modifies agents or Codex configuration.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import sys
import uuid

NAME = 'create-deviceshifu'
BUNDLE = Path(__file__).resolve().parents[1]


def reject_links(path):
    for parent in (path, *path.parents):
        if parent.is_symlink():
            raise ValueError(f'Refusing symlinked path: {parent}')


def snapshot(path):
    """Capture directory structure, bytes and modes, including empty directories."""
    reject_links(path)
    if not path.exists():
        return None
    if not path.is_dir():
        raise ValueError(f'Expected a skill directory: {path}')
    result = {}
    for entry in (path, *sorted(path.rglob('*'))):
        reject_links(entry)
        if not entry.is_dir() and not entry.is_file():
            raise ValueError(f'Unsupported special file: {entry}')
        result[entry.relative_to(path).as_posix()] = (
            stat.S_IMODE(entry.stat().st_mode),
            entry.read_bytes() if entry.is_file() else None,
        )
    return result


def digest(data):
    if data is None:
        return None
    h = hashlib.sha256()
    for key, (mode, contents) in sorted(data.items()):
        h.update(json.dumps([key, mode, contents is None]).encode())
        h.update(b'\0')
        if contents is not None:
            h.update(hashlib.sha256(contents).digest())
    return h.hexdigest()


def restore(path, data):
    reject_links(path)
    if path.exists():
        shutil.rmtree(path)
    if data is None:
        return
    path.mkdir(parents=True)
    for key, (mode, contents) in data.items():
        target = path / key
        if contents is None:
            target.mkdir(parents=True, exist_ok=True)
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(contents)
            target.chmod(mode)
    # Apply directory modes after all children have been written.
    for key, (mode, contents) in reversed(list(data.items())):
        if contents is None:
            (path / key).chmod(mode)


def write_json(path, value):
    temporary = path.with_name('.' + path.name + '-' + uuid.uuid4().hex)
    try:
        temporary.write_text(json.dumps(value, indent=2) + '\n')
        temporary.chmod(0o600)
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def roots(args):
    if args.user:
        home = Path.home().resolve()
        codex = Path(args.codex_home or os.environ.get('CODEX_HOME', home / '.codex')).expanduser().resolve()
        skills = home / '.agents/skills'
    else:
        if args.codex_home:
            raise ValueError('--codex-home requires --user')
        project = Path(args.project).expanduser().resolve(strict=True)
        if not project.is_dir():
            raise ValueError('--project requires an existing directory')
        codex, skills = project / '.codex', project / '.agents/skills'
    return codex, skills / NAME


def read_state(path, target):
    reject_links(path)
    if not path.exists():
        return None
    state = json.loads(path.read_text())
    if (not isinstance(state, dict) or state.get('schema') != 1
            or state.get('bundle') != NAME or state.get('target') != str(target)
            or not isinstance(state.get('version'), str)
            or not isinstance(state.get('digest'), str)
            or not re.fullmatch(r'[0-9a-f]{64}', state['digest'])):
        raise ValueError('Invalid installation ownership/state')
    if state.get('installation_mode','full') not in ('full','selected'):
        raise ValueError('Invalid installation mode')
    versions=state.get('item_versions',{})
    if not isinstance(versions,dict) or any(key != 'skill:'+NAME or not isinstance(value,str) for key,value in versions.items()):
        raise ValueError('Invalid item version metadata')
    return state


def check_engineering_ownership(codex):
    path = codex / 'skillbundle/state.json'
    reject_links(path)
    if not path.exists():
        return
    state = json.loads(path.read_text())
    if not isinstance(state, dict) or not isinstance(state.get('managed'), dict):
        raise ValueError('Cannot verify engineering ownership; inspect its installation state')
    if 'skill:' + NAME in state['managed']:
        raise ValueError('Engineering still owns create-deviceshifu. Update engineering first, then install this collection.')


def plan(args):
    skills=set(getattr(args,'skill',None) or [])
    agents=set(getattr(args,'agent',None) or [])
    if skills-{NAME} or agents:
        raise ValueError('Unknown selected skill or agent')
    codex, target = roots(args)
    state_dir = codex / (NAME + '-bundle')
    reject_links(state_dir)
    check_engineering_ownership(codex)
    state = read_state(state_dir / 'state.json', target)
    current = snapshot(target)
    changed = state is not None and digest(current) != state['digest']
    if args.command == 'status':
        status='NOT_INSTALLED' if state is None else ('MODIFIED' if changed else 'INSTALLED')
        version=state.get('item_versions',{}).get('skill:'+NAME,state['version']) if state else None
        mode=state.get('installation_mode','full') if state else None
        return {'status':status,'version':version,'target':str(target),'installation_mode':mode,
                'items':[{'item':'skill:'+NAME,'status':status,'version':version,'installation_mode':mode}]}, None
    if args.command == 'install' and state is not None:
        mode=state.get('installation_mode','full') if skills else 'full'
        result={'operation':'install','version':state['version'],'target':str(target),
                'dry_run':args.dry_run,'locally_modified':changed,'already_installed':True,
                'installation_mode':mode}
        return result,(state_dir,target,state,current,current)
    if args.command in ('update', 'uninstall') and state is None:
        raise ValueError('No managed installation; install first')
    if state is None and current is not None:
        raise ValueError(f'Unowned skill directory: {target}. Move it aside or choose another scope.')
    if changed and not args.backup_modified:
        raise ValueError('Locally modified or missing skill; review edits and use --backup-modified to retain a backup')
    payload = None
    version = state['version'] if state else None
    if args.command != 'uninstall':
        version = (BUNDLE / 'VERSION').read_text().strip()
        if not re.fullmatch(r'\d+\.\d+\.\d+', version):
            raise ValueError('Invalid collection version')
        payload = snapshot(BUNDLE / 'skills' / NAME)
        if payload is None or 'SKILL.md' not in payload:
            raise ValueError('Incomplete skill source')
        content = payload['SKILL.md'][1]
        if content is None or not content.startswith(b'---\n') or f'\nname: {NAME}\n'.encode() not in content:
            raise ValueError('Invalid skill metadata')
    result = {'operation': args.command, 'version': version, 'target': str(target),
              'dry_run': args.dry_run, 'locally_modified': changed,
              'installation_mode': ('selected' if skills else 'full') if state is None else state.get('installation_mode','full')}
    return result, (state_dir, target, state, current, payload)


@contextmanager
def locked(state_dir):
    state_dir.mkdir(parents=True, exist_ok=True)
    lock = state_dir / 'operation.lock'
    fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    try:
        os.close(fd)
        yield
    finally:
        lock.unlink()


def perform(args):
    result, prepared = plan(args)
    if args.command == 'status' or args.dry_run:
        return result
    state_dir, target, state, current, payload = prepared
    with locked(state_dir):
        # Recheck state, content, and cross-collection ownership after taking the lock.
        fresh_result, fresh = plan(args)
        if fresh_result != result or fresh != prepared:
            raise ValueError('Installation changed after planning; retry')
        if result.get('already_installed'):
            if state.get('installation_mode','full') != result['installation_mode']:
                updated=dict(state,installation_mode=result['installation_mode'])
                write_json(state_dir / 'state.json',updated)
            return result
        backup = state_dir / 'backups' / (datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S') + '-' + uuid.uuid4().hex)
        reject_links(backup)
        backup.mkdir(parents=True)
        if current is not None:
            restore(backup / 'skill', current)
        write_json(backup / 'state.before.json', state)
        write_json(backup / 'snapshot.json', {'operation': args.command, 'target': str(target), 'digest': digest(current)})
        state_path = state_dir / 'state.json'
        previous_state = state_path.read_bytes() if state_path.exists() else None
        try:
            restore(target, payload)
            if args.command == 'uninstall':
                state_path.unlink()
            else:
                write_json(state_path, {'schema': 1, 'bundle': NAME, 'version': result['version'],
                                       'target': str(target), 'digest': digest(payload),
                                       'installation_mode': result['installation_mode'],
                                       'item_versions': {'skill:'+NAME:result['version']}})
        except Exception as original:
            try:
                restore(target, current)
                if previous_state is None:
                    state_path.unlink(missing_ok=True)
                else:
                    state_path.write_bytes(previous_state)
                    state_path.chmod(0o600)
            except Exception as rollback:
                raise RuntimeError(f'Operation failed ({original}); rollback failed ({rollback}). Recover from {backup}') from original
            raise
        result['backup'] = str(backup)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=('install', 'update', 'status', 'uninstall'))
    scope = parser.add_mutually_exclusive_group(required=True)
    scope.add_argument('--user', action='store_true')
    scope.add_argument('--project', type=Path)
    parser.add_argument('--codex-home', type=Path)
    parser.add_argument('--skill', action='append', default=[])
    parser.add_argument('--agent', action='append', default=[])
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--backup-modified', action='store_true')
    args = parser.parse_args()
    if args.command == 'status' and (args.dry_run or args.backup_modified):
        parser.error('status does not accept mutation options')
    print(json.dumps(perform(args), indent=2))


if __name__ == '__main__':
    if sys.version_info < (3, 11):
        raise SystemExit('Python 3.11 or later is required')
    try:
        main()
    except (OSError, ValueError, RuntimeError) as exc:
        print(f'ERROR: {exc}', file=sys.stderr)
        raise SystemExit(1)
