#!/usr/bin/env python3
"""Safe local installer for deck skills + standalone Codex agents (Python 3.11+).
Never edits config.toml/AGENTS.md, installs dependencies, or replaces unowned files.
"""
from __future__ import annotations
import argparse
from contextlib import contextmanager
from datetime import datetime,timezone
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import tomllib
import uuid

BUNDLE=Path(__file__).resolve().parents[1]
NAMES=('deck_source_analyst','deck_experience_builder','deck_data_modeler','deck_visual_reviewer')
SKILLS=('deck','deck-review')
DEFAULT_POLICY={
    'deck_source_analyst': {'model':'gpt-6.1-sol','model_reasoning_effort':'medium'},
    'deck_experience_builder': {'model':'gpt-6.1-sol','model_reasoning_effort':'high'},
    'deck_data_modeler': {'model':'gpt-6.1-sol','model_reasoning_effort':'high'},
    'deck_visual_reviewer': {'model':'gpt-6.1-sol','model_reasoning_effort':'high'},
}


def digest(data):return hashlib.sha256(data).hexdigest()
def load(path):return json.loads(Path(path).read_text(encoding='utf-8'))
def atomic(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    fd,tmp=tempfile.mkstemp(prefix='.'+path.name+'.',dir=path.parent)
    try:
        with os.fdopen(fd,'wb') as f:f.write(data)
        os.replace(tmp,path)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)

def json_bytes(obj):return (json.dumps(obj,ensure_ascii=False,indent=2)+'\n').encode()

def roots(args):
    if args.user:
        home=Path.home().resolve()
        codex=Path(args.codex_home or os.environ.get('CODEX_HOME',str(home/'.codex'))).expanduser().resolve()
        return {'skills':str(home/'.agents/skills'),'agents':str(codex/'agents'),'state':str(codex/'deck-bundle')}
    project=Path(args.project).expanduser().resolve(strict=True)
    if not project.is_dir():raise ValueError('--project requires an existing project directory.')
    if args.codex_home:raise ValueError('--codex-home is only for --user installations.')
    return {'skills':str(project/'.agents/skills'),'agents':str(project/'.codex/agents'),'state':str(project/'.codex/deck-bundle')}


def target(layout,key):
    parts=Path(key).parts
    if Path(key).is_absolute() or '..' in parts or not parts:raise ValueError('Unsafe managed key.')
    if parts[0]=='skills' and len(parts)>=3 and parts[1] in SKILLS:
        base=Path(layout['skills']);relative=Path(*parts[1:])
    elif parts[0]=='agents' and len(parts)==2 and parts[1] in tuple(n+'.toml' for n in NAMES):
        base=Path(layout['agents']);relative=Path(parts[1])
    else:raise ValueError(f'Unowned path in manifest/state: {key}')
    path=base/relative
    # Reject symlink components below, including skill/agent root itself.
    walk=path
    while walk!=base.parent and walk!=walk.parent:
        if walk.is_symlink():raise ValueError(f'Refusing a symlinked install path: {walk}')
        walk=walk.parent
    if not path.resolve().is_relative_to(base.resolve()):raise ValueError('Path escapes install root.')
    return path


def validate_policy(policy):
    clean={}
    for name,fields in policy.items():
        if name.startswith('_'):continue
        if name not in NAMES or not isinstance(fields,dict):raise ValueError(f'Unknown agent policy: {name}')
        if set(fields)-{'model','model_reasoning_effort'}:raise ValueError('Model policy only accepts model and model_reasoning_effort.')
        for key,value in fields.items():
            if not isinstance(value,str) or not value.strip() or '\n' in value:raise ValueError(f'Invalid {key} for {name}')
            if key=='model_reasoning_effort' and value not in ('minimal','low','medium','high','xhigh','max'):raise ValueError(f'Invalid effort: {value}')
        clean[name]=fields
    return clean


def payload(policy, selected=None):
    selected = all_items() if selected is None else selected
    files={}
    for skill in SKILLS:
        if 'skill:'+skill not in selected:continue
        source=BUNDLE/'skills'/skill
        if not (source/'SKILL.md').is_file():raise ValueError(f'Incomplete bundle: {skill}')
        for path in source.rglob('*'):
            if path.is_symlink():raise ValueError(f'Source symlink not allowed: {path}')
            if path.is_file() and '__pycache__' not in path.parts and path.suffix!='.pyc':
                files['skills/'+path.relative_to(BUNDLE/'skills').as_posix()]=path.read_bytes()
    for name in NAMES:
        if 'agent:'+name not in selected:continue
        raw=(BUNDLE/'agents'/(name+'.toml')).read_text(encoding='utf-8')
        prefix=''.join(f'{k} = {json.dumps(v)}\n' for k,v in policy.get(name,{}).items())
        data=(prefix+raw).encode(); parsed=tomllib.loads(data.decode())
        if parsed.get('name')!=name or not parsed.get('developer_instructions'):raise ValueError('Invalid agent configuration.')
        if parsed.get('model')=='gpt-6.1-sol' and parsed.get('model_reasoning_effort')=='minimal':
            raise ValueError('gpt-6.1-sol does not support minimal reasoning effort; use low or higher.')
        files['agents/'+name+'.toml']=data
    return files


def read_state(state_path,layout):
    if not state_path.exists():return None
    if state_path.is_symlink():raise ValueError('State file cannot be a symlink.')
    state=load(state_path)
    if state.get('bundle_id')!='codex-deck-bundle' or state.get('layout')!=layout:raise ValueError('State ownership/layout mismatch.')
    if state.get('installation_mode','full') not in ('full','selected'):
        raise ValueError('Invalid installation mode.')
    versions=state.get('item_versions',{})
    if not isinstance(versions,dict) or any(key not in all_items() or not isinstance(value,str) for key,value in versions.items()):
        raise ValueError('Invalid item version metadata.')
    for key,info in state.get('files',{}).items():
        target(layout,key)
        if not isinstance(info.get('sha256'),str):raise ValueError('Invalid state checksum.')
    return state


@contextmanager
def locked(state_dir):
    state_dir.mkdir(parents=True,exist_ok=True)
    lock=state_dir/'operation.lock'
    fd=os.open(lock,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    try:
        os.write(fd,f'pid={os.getpid()}\n'.encode());os.close(fd)
        yield
    finally:
        lock.unlink(missing_ok=True)


def all_items():
    return {'skill:'+name for name in SKILLS} | {'agent:'+name for name in NAMES}


def file_item(key):
    parts=key.split('/')
    return 'skill:'+parts[1] if parts[0]=='skills' else 'agent:'+Path(parts[1]).stem


def selection(args):
    chosen={'skill:'+name for name in (getattr(args,'skill',None) or [])}
    chosen.update('agent:'+name for name in (getattr(args,'agent',None) or []))
    unknown=chosen-all_items()
    if unknown:raise ValueError('Unknown selected items: '+', '.join(sorted(unknown)))
    return chosen


def perform(args):
    explicit=selection(args)
    layout=roots(args);state_dir=Path(layout['state']);state_path=state_dir/'state.json'
    if state_dir.is_symlink():raise ValueError('State directory cannot be a symlink.')
    state=read_state(state_path,layout)
    owned=state['files'] if state else {}
    installed={file_item(key) for key in owned}
    versions={item:state.get('item_versions',{}).get(item,state['version']) for item in installed} if state else {}
    mode=state.get('installation_mode','full') if state else 'selected'
    if args.command=='status':
        changed=[];missing=[]
        for key,meta in owned.items():
            path=target(layout,key)
            if not path.exists():missing.append(key)
            elif not path.is_file() or digest(path.read_bytes())!=meta['sha256']:changed.append(key)
        rows=[]
        for item in sorted(explicit or all_items()):
            if item not in installed:status='NOT_INSTALLED'
            elif any(file_item(key)==item for key in missing):status='MISSING'
            elif any(file_item(key)==item for key in changed):status='MODIFIED'
            else:status='INSTALLED'
            rows.append({'item':item,'status':status,'version':versions.get(item),'installation_mode':mode if state else None})
        print(json.dumps({'version':state['version'] if state else None,'managed_files':len(owned),'modified':changed,'missing':missing,'layout':layout,'model_policy':state.get('model_policy',{}) if state else {},'installation_mode':mode if state else None,'items':rows},ensure_ascii=False,indent=2));return 0
    if args.command in ('update','uninstall') and not state:raise ValueError('No matching managed installation; refusing to guess paths.')
    selected=explicit or (installed if args.command=='uninstall' or (args.command=='update' and mode=='selected') else all_items())
    if args.command in ('update','uninstall') and explicit-installed:
        raise ValueError('Selected items are not installed: '+', '.join(sorted(explicit-installed)))
    active=selected-installed if args.command=='install' else selected
    old={key:meta for key,meta in owned.items() if file_item(key) in active}
    policy={name:dict(fields) for name,fields in DEFAULT_POLICY.items()}
    if state:
        for name,fields in state.get('model_policy',{}).items():policy[name]={**policy.get(name,{}),**fields}
    if args.model_policy:
        overrides=validate_policy(load(args.model_policy))
        selected_agents={item.split(':',1)[1] for item in selected if item.startswith('agent:')}
        if not selected_agents:raise ValueError('--model-policy requires selected agents.')
        if set(overrides)-selected_agents:raise ValueError('Model policy contains unselected agents.')
        for name in selected_agents:
            if 'agent:'+name in active:
                if name in overrides:policy[name]={**policy.get(name,{}),**overrides[name]}
    new=payload(policy,active) if args.command!='uninstall' else {}
    for item in active-installed:
        if item.startswith('skill:'):
            directory=Path(layout['skills'])/item.split(':',1)[1]
            if directory.exists() and (not directory.is_dir() or any(directory.iterdir())):
                raise ValueError(f'Existing unowned skill directory: {directory}. Rename it or choose project scope; nothing was overwritten.')
    conflicts=[];operations=[]
    for key in sorted(set(old)|set(new)):
        path=target(layout,key)
        if path.exists() and not path.is_file():raise ValueError(f'Expected file: {path}')
        current=path.read_bytes() if path.exists() else None
        if key not in old and current is not None:raise ValueError(f'Unowned file collision: {path}')
        modified=key in old and (current is None or digest(current)!=old[key]['sha256'])
        if modified:conflicts.append(key)
        wanted=new.get(key)
        if current!=wanted:operations.append((key,path,current,wanted))
    if conflicts and not args.backup_modified:
        raise ValueError('Locally modified/missing managed files; refusing to discard edits:\n'+'\n'.join(conflicts)+'\nUse --backup-modified only after reviewing the differences; a backup is kept.')
    plan={'operation':args.command,'version':(BUNDLE/'VERSION').read_text().strip(),'writes':sum(x[3] is not None for x in operations),'deletes':sum(x[3] is None for x in operations),'locally_modified':conflicts,'layout':layout,'dry_run':args.dry_run,'config_and_agents_md':'unchanged'}
    print(json.dumps(plan,ensure_ascii=False,indent=2))
    if args.dry_run:return 0
    if args.command=='install' and not active and (explicit or mode=='full'):
        print('Already installed; managed items left unchanged.');return 0
    with locked(state_dir):
        # Guard against a concurrent installer changing the state after planning.
        fresh=read_state(state_path,layout)
        if fresh!=state:raise ValueError('Installation state changed; retry.')
        for _,path,current,_ in operations:
            now=path.read_bytes() if path.exists() else None
            if now!=current:raise ValueError(f'File changed after planning: {path}')
        snapshot=state_dir/'backups'/(datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S')+'-'+uuid.uuid4().hex[:8])
        snapshot.mkdir(parents=True)
        backup_meta={}
        for key,_,current,_ in operations:
            backup_meta[key]={'existed':current is not None,'sha256':digest(current) if current is not None else None}
            if current is not None:atomic(snapshot/key,current)
        atomic(snapshot/'snapshot.json',json_bytes(backup_meta))
        previous_state=state_path.read_bytes() if state_path.exists() else None
        if previous_state is not None:atomic(snapshot/'state.before.json',previous_state)
        applied=[]
        try:
            for key,path,current,wanted in operations:
                if wanted is None:path.unlink(missing_ok=True)
                else:atomic(path,wanted)
                applied.append((path,current))
            next_files={key:meta for key,meta in owned.items() if file_item(key) not in active}
            next_files.update({key:{'sha256':digest(data)} for key,data in new.items()})
            next_versions={item:version for item,version in versions.items() if item not in active}
            if args.command!='uninstall':next_versions.update({item:plan['version'] for item in active})
            for name in list(policy):
                if 'agent:'+name not in next_versions:policy.pop(name)
            next_mode=('selected' if explicit else mode) if args.command=='uninstall' else ('full' if args.command=='install' and not explicit else mode)
            if not next_files:
                state_path.unlink(missing_ok=True)
            else:
                next_state={'bundle_id':'codex-deck-bundle','version':plan['version'],'layout':layout,'model_policy':policy,
                            'files':next_files,'item_versions':next_versions,'installation_mode':next_mode,
                            'updated_at':datetime.now(timezone.utc).isoformat(),'last_backup':str(snapshot)}
                atomic(state_path,json_bytes(next_state))
        except Exception:
            for path,current in reversed(applied):
                if current is None:path.unlink(missing_ok=True)
                else:atomic(path,current)
            if previous_state is None:state_path.unlink(missing_ok=True)
            else:atomic(state_path,previous_state)
            raise
        if args.command=='uninstall':
            for s in SKILLS:
                if 'skill:'+s not in active:continue
                folder=Path(layout['skills'])/s
                if folder.is_dir():
                    for d in sorted((p for p in folder.rglob('*') if p.is_dir()),key=lambda p:len(p.parts),reverse=True):
                        try:d.rmdir()
                        except OSError:pass
                    try:folder.rmdir()
                    except OSError:pass
        print(f'Completed. Recovery backup: {snapshot}')
        print('config.toml and AGENTS.md were not changed. Restart Codex if discovery is stale.')
    return 0


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('command',choices=['install','update','uninstall','status'])
    scope=p.add_mutually_exclusive_group(required=True);scope.add_argument('--user',action='store_true');scope.add_argument('--project')
    p.add_argument('--codex-home',help='Optional custom CODEX_HOME for --user installs; skills stay under ~/.agents/skills.')
    p.add_argument('--skill',action='append',default=[])
    p.add_argument('--agent',action='append',default=[])
    p.add_argument('--dry-run',action='store_true',help='Print plan; make no filesystem changes.')
    p.add_argument('--backup-modified',action='store_true',help='Explicitly allow replacing/removing locally edited managed files after backing them up.')
    p.add_argument('--model-policy',help='Optional per-role model/effort JSON. Existing policy is retained on update unless replaced.')
    a=p.parse_args()
    if a.command in ('status','uninstall') and a.model_policy:raise ValueError('--model-policy only applies to install/update.')
    return perform(a)


if __name__=='__main__':
    try:raise SystemExit(main())
    except (ValueError,OSError,tomllib.TOMLDecodeError) as e:
        print(f'ERROR: {e}',file=sys.stderr);raise SystemExit(2)
