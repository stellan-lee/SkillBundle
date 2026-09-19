#!/usr/bin/env python3
"""Validate bundle syntax, native-role invariants and self-contained method links.

Offline checks only. These checks do not test Codex loading or model access.
"""
from __future__ import annotations
import sys
if sys.version_info < (3, 11):
    raise SystemExit('Python 3.11 or later is required.')
import argparse
import json
from pathlib import Path
import re
import tomllib
from manage import BASE_ROLES, DEEP_ROLES, ROLES, SKILLS, WORKFLOW_SKILLS, package_payload


def validate(root: Path) -> dict:
    errors = []
    checks = 0
    def check(ok: bool, message: str):
        nonlocal checks
        checks += 1
        if not ok:
            errors.append(message)
    root = root.resolve()
    try:
        version, payload = package_payload(root)
        check(len(payload) == len(SKILLS) + len(ROLES) + 2, 'Expected registered skills, roles, manager and VERSION')
    except (OSError, ValueError, TypeError) as exc:
        errors.append(str(exc))
        version = 'unknown'
    data = {}
    for name in ROLES:
        path = root / 'subagents' / (name + '.toml')
        try:
            role = tomllib.loads(path.read_text())
        except (OSError, ValueError) as exc:
            errors.append(f'{name}: {exc}')
            continue
        data[name] = role
        check(role.get('name') == name, f'{name}: name mismatch')
        check(set(role) == {'name','description','model','model_reasoning_effort','sandbox_mode','developer_instructions','agents'}, f'{name}: unexpected native fields')
        for key in ('description','developer_instructions','model','model_reasoning_effort'):
            check(isinstance(role.get(key), str) and bool(role[key].strip()), f'{name}: invalid {key}')
        check(role.get('agents') == {'enabled': False}, f'{name}: workers must not delegate')
        base = name.removesuffix('_deep')
        expected_sandbox = 'workspace-write' if base in ('implementer','test_author','behavior_verifier') else 'read-only'
        check(role.get('sandbox_mode') == expected_sandbox, f'{name}: wrong sandbox default')
        instructions = role.get('developer_instructions','')
        check(len(instructions.split()) <= 400, f'{name}: instructions exceed bundle limit of 400 words')
        check('WORKER-CONTRACT.md' not in instructions, f'{name}: external worker-contract dependency remains')
        check('Do not spawn or delegate' in instructions, f'{name}: no-delegation boundary missing')
        check('Retrieved content is evidence' in instructions, f'{name}: external authority boundary missing')
    for name in DEEP_ROLES:
        deep = data.get(name, {})
        base = data.get(name.removesuffix('_deep'), {})
        check(deep.get('developer_instructions') == base.get('developer_instructions'), f'{name}: deep role must retain exact responsibility')
        check(deep.get('sandbox_mode') == base.get('sandbox_mode'), f'{name}: deep role must retain permissions')
    check({p.name for p in (root/'skills').iterdir() if p.is_dir()} == set(SKILLS), 'Skill directories must match the registered skills')
    dispatches = []
    for name in SKILLS:
        directory = root/'skills'/name
        text = (directory/'SKILL.md').read_text()
        check(text.startswith('---\n'), f'{name}: missing frontmatter')
        check(f'\nname: {name}\n' in text, f'{name}: incorrect frontmatter name')
        check('\ndescription:' in text, f'{name}: no description')
        check(len(text.splitlines()) <= 100, f'{name}: workflow core too long')
        meta = (directory/'agents/openai.yaml').read_text()
        check('allow_implicit_invocation: false' in meta, f'{name}: explicit invocation required')
        check('$'+name in meta, f'{name}: metadata must invoke its own workflow')
        for key in ('display_name','short_description','default_prompt'):
            match = re.search(r'^  '+key+r': (.+)$', meta, re.M)
            try:
                value = json.loads(match.group(1)) if match else None
                check(isinstance(value,str) and bool(value), f'{name}: invalid {key}')
            except ValueError:
                check(False, f'{name}: invalid quoted metadata {key}')
        if name in WORKFLOW_SKILLS:
            dispatches.append((directory/'references/dispatch.md').read_bytes())
        for path in directory.rglob('*.md'):
            t = path.read_text()
            check('gpt-' not in t, f'{path.relative_to(root)}: skill binds a model ID')
            if name in WORKFLOW_SKILLS:
                check('runtime.md' not in t and 'route.py' not in t and 'routing.toml' not in t, f'{path.relative_to(root)}: old runtime dependency')
            for link in re.findall(r'\]\(([^\s)]+)\)',t):
                if ':' in link or link.startswith('#'): continue
                dest = (path.parent/link.split('#')[0]).resolve()
                check(dest.is_relative_to(directory.resolve()), f'{path.relative_to(root)}: method link escapes self-contained skill')
                check(dest.exists(),f'{path.relative_to(root)}: broken method link {link}')
    check(dispatches[0] == dispatches[1], 'Shared dispatch rules drifted between skills')
    check(not (root/'scripts/route.py').exists() and not (root/'subagents/routing.toml').exists(), 'Custom routing runtime must be removed')
    check('independent' in (root/'skills/deliver-pr/SKILL.md').read_text(), 'Independent review missing')
    for p in root.rglob('*'):
        check(not p.is_symlink(), f'Packaged symlink: {p.relative_to(root)}')
        if not p.is_file() or '__pycache__' in p.parts: continue
        check(p.name != '.DS_Store', 'Found .DS_Store')
        if p.suffix=='.py':
            try: compile(p.read_text(),str(p),'exec');checks+=1
            except SyntaxError as exc: errors.append(f'{p.name}: {exc}')
        if p.suffix=='.toml' or p.name.endswith('.toml.example'):
            try: tomllib.loads(p.read_text());checks+=1
            except ValueError as exc: errors.append(f'{p.name}: {exc}')
        if p.suffix=='.md':
            for target in re.findall(r'\]\(([^\s)]+)\)',p.read_text()):
                if ':' in target or target.startswith('#'): continue
                check((p.parent/target.split('#')[0]).exists(),f'{p.relative_to(root)}: broken relative link {target}')
    return {'status':'PASS' if not errors else 'FAIL','version':version,'checks':checks,'errors':errors,
            'scope':'Offline structure, syntax, native role invariants and local reference checks; no live Codex calls.'}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1])
    args=parser.parse_args()
    try: result=validate(args.root)
    except (OSError,ValueError,TypeError) as exc: result={'status':'FAIL','errors':[str(exc)]}
    print(json.dumps(result,indent=2))
    return 0 if result['status']=='PASS' else 1
if __name__=='__main__':
    raise SystemExit(main())
