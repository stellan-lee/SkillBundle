"""Read-only catalog and immutable selections; never executes skill content."""
from dataclasses import dataclass
import json
from pathlib import Path
import re
import tomllib

@dataclass(frozen=True)
class Item:
    collection: str
    kind: str
    name: str
    description: str
    source: Path
    @property
    def key(self):
        return f'{self.kind}:{self.name}'

@dataclass(frozen=True)
class Plan:
    mode: str
    collections: tuple[str, ...]
    items: tuple[Item, ...]
    def selectors(self, collection):
        return tuple(i for i in self.items if i.collection == collection) if self.mode == 'skill' else ()


def catalog(root, registry):
    items = []
    seen = set()
    for name, entry in registry.items():
        base = (root / entry['path']).resolve()
        sources = [('skill', p.parent) for p in sorted((base / 'skills').glob('*/SKILL.md'))]
        directory = entry.get('agents_dir')
        if directory is not None:
            if not isinstance(directory, str) or Path(directory).is_absolute() or '..' in Path(directory).parts:
                raise ValueError(f'Invalid agents_dir for {name}')
            agent_root = base / directory
            if not agent_root.resolve().is_relative_to(base):
                raise ValueError(f'Agent directory escapes collection: {name}')
            sources += [('agent', p) for p in sorted(agent_root.glob('*.toml'))]
        for kind, source in sources:
            if not source.resolve().is_relative_to(base):
                raise ValueError(f'Catalog source escapes collection: {source}')
            native = source.name if kind == 'skill' else source.stem
            if not re.fullmatch(r'[a-z][a-z0-9_-]*', native):
                raise ValueError(f'Invalid native name: {native}')
            if kind == 'agent':
                metadata = tomllib.loads(source.read_text())
                if metadata.get('name') != native:
                    raise ValueError(f'Agent name does not match file: {source}')
                description = metadata.get('description', '')
            else:
                text = (source / 'SKILL.md').read_text()
                frontmatter = text.split('---', 2)
                if len(frontmatter) != 3 or frontmatter[0].strip():
                    raise ValueError(f'Missing skill frontmatter: {source}')
                header = frontmatter[1]
                declared = re.search(r'^name:\s*([^\n]+)', header, re.M)
                if not declared or declared.group(1).strip().strip('"\'') != native:
                    raise ValueError(f'Skill name does not match directory: {source}')
                match = re.search(r'^description:\s*([^\n]+)(?:\n((?:[ \t]+[^\n]*\n?)*))?', header, re.M)
                description = native
                if match:
                    raw = match.group(1).strip()
                    description = ' '.join((match.group(2) or '').split()) if raw in ('>', '>-', '>+', '|', '|-', '|+') else raw.strip('"\'')
            key = (kind, native)
            if key in seen:
                raise ValueError(f'Ambiguous catalog name: {kind}:{native}')
            seen.add(key)
            items.append(Item(name, kind, native, description, source))
    return tuple(items)


def make_plan(registry, items, *, mode, collections=(), skills=(), agents=()):
    if mode == 'bundle':
        if skills or agents:
            raise ValueError('Item selectors require --mode skill')
        names = tuple(dict.fromkeys(collections))
        if not names or any(n not in registry for n in names):
            raise ValueError('Select at least one known collection')
        return Plan(mode, names, tuple(i for i in items if i.collection in names))
    if collections:
        raise ValueError('A collection argument cannot be combined with skill mode')
    keys = {f'skill:{n}' for n in skills} | {f'agent:{n}' for n in agents}
    unknown = keys - {i.key for i in items}
    if unknown:
        raise ValueError('Unknown selection: ' + ', '.join(sorted(unknown)))
    selected = tuple(i for i in items if i.key in keys)
    return Plan(mode, tuple(n for n in registry if any(i.collection == n for i in selected)), selected)


def companions(root, registry, items):
    result = {}
    valid = {i.name for i in items if i.kind == 'agent'}
    for name, entry in registry.items():
        path = root / entry['path'] / 'companions.json'
        if not path.exists():
            continue
        data = json.loads(path.read_text())
        if not isinstance(data, dict):
            raise ValueError(f'Invalid companion metadata: {path}')
        for skill, agents in data.items():
            if not any(i.collection == name and i.kind == 'skill' and i.name == skill for i in items):
                raise ValueError(f'Unknown companion skill: {skill}')
            if not isinstance(agents, list) or any(not isinstance(a, str) or a not in valid for a in agents):
                raise ValueError(f'Unknown companion agent for {skill}')
            result[skill] = tuple(agents)
    return result
