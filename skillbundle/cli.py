#!/usr/bin/env python3
"""Manage local skill collections from this checkout. Requires Python 3.11+."""
from __future__ import annotations

import sys

if sys.version_info < (3, 11):
    raise SystemExit("Python 3.11 or later is required.")

import argparse
import json
import os
from pathlib import Path
import re
import subprocess
from dataclasses import replace
from .catalog import catalog, companions, make_plan
from . import ui, user_agents

ROOT = Path(__file__).resolve().parents[1]
ADAPTERS = {"engineering": "--repo", "deck": "--project", "skill": "--project"}


def load_bundles(root: Path) -> dict:
    registry = json.loads((root / "bundles.json").read_text(encoding="utf-8"))
    if not isinstance(registry, dict) or not registry:
        raise ValueError("bundles.json must contain a nonempty collection mapping.")
    for name, entry in registry.items():
        if not re.fullmatch(r"[a-z][a-z0-9-]*", name) or name == "all":
            raise ValueError(f"Invalid collection name: {name}")
        if (not isinstance(entry, dict) or not isinstance(entry.get("adapter"), str)
                or entry["adapter"] not in ADAPTERS):
            raise ValueError(f"Unsupported manager adapter for {name}")
        relative = entry.get("path")
        if not isinstance(relative, str):
            raise ValueError(f"Missing bundle path for {name}")
        path = Path(relative)
        if path.is_absolute() or ".." in path.parts or path.parts[:1] != ("bundles",):
            raise ValueError(f"Bundle path must be beneath bundles/: {name}")
        bundle = root / path
        if not bundle.resolve().is_relative_to((root / "bundles").resolve()):
            raise ValueError(f"Bundle path escapes bundles/: {name}")
        for required in ("scripts/manage.py", "VERSION"):
            if not (bundle / required).is_file():
                raise ValueError(f"Incomplete collection {name}: missing {required}")
        if not isinstance(entry.get("description"), str):
            raise ValueError(f"Missing description for {name}")
    return registry


def parser_for(registry: dict) -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog="Examples: ./skills install engineering --user; ./skills update all --user --dry-run",
    )
    parser.add_argument("action", choices=("list", "install", "update", "status", "uninstall"))
    parser.add_argument("collection", nargs="?", choices=(*registry, "all"))
    scope = parser.add_mutually_exclusive_group()
    scope.add_argument("--user", action="store_true", help="Install for the current user")
    scope.add_argument("--project", type=Path, help="Install in an existing project directory")
    parser.add_argument("--codex-home", type=Path, help="Override CODEX_HOME with --user; skills stay in ~/.agents/skills")
    parser.add_argument("--dry-run", action="store_true", help="Preview install/update/uninstall without writing files")
    parser.add_argument("--replace", action="store_true", help="Engineering only: back up and replace conflicting unowned paths")
    parser.add_argument("--backup-modified", action="store_true", help="Deck/standalone skills: back up and replace/remove locally edited managed files")
    parser.add_argument("--model-policy", type=Path, help="Deck only: model policy JSON for install/update (retained on update)")
    parser.add_argument("--mode", choices=("bundle", "skill"))
    parser.add_argument("--skill", action="append", default=[])
    parser.add_argument("--agent", action="append", default=[])
    parser.add_argument("--tui", action="store_true")
    return parser


def validate_args(parser: argparse.ArgumentParser, args: argparse.Namespace, registry: dict, *, plan=None) -> list[str]:
    if args.collection and (args.skill or args.agent or args.mode == 'skill'):
        parser.error('A collection argument cannot be combined with item selectors or skill mode')
    if args.mode == 'bundle' and (args.skill or args.agent):
        parser.error('Item selectors require --mode skill')
    args.mode = args.mode or ('skill' if args.skill or args.agent else 'bundle')
    names = list(plan.collections) if plan is not None else (list(registry) if args.collection in (None, "all") else [args.collection])
    if args.action == "list":
        if any((args.user, args.project is not None, args.codex_home is not None,
                args.dry_run, args.replace, args.backup_modified, args.model_policy is not None,
                args.tui, args.skill, args.agent)):
            parser.error("list accepts only an optional collection name and --mode")
        return names
    if args.tui and args.action != 'install':
        parser.error('--tui applies only to install')
    if args.collection is None and args.mode == 'bundle' and not args.interactive and plan is None:
        parser.error('choose a collection or all, or use install --tui')
    if args.mode == 'skill':
        selected = make_plan(registry, args.catalog, mode='skill', skills=args.skill, agents=args.agent)
        names = list(selected.collections)
        if not names and args.action == 'status':
            names = list(registry)
        elif not names and not args.interactive:
            parser.error('Select at least one --skill or --agent')
    if not args.user and args.project is None and not args.interactive:
        parser.error("choose --user or --project PATH")
    if args.codex_home is not None and not args.user and not args.interactive:
        parser.error("--codex-home requires --user")
    if args.project is not None:
        args.project = args.project.expanduser().resolve()
        if not args.project.is_dir():
            parser.error("--project requires an existing directory")
    if args.action == "status" and any((args.dry_run, args.replace, args.backup_modified, args.model_policy is not None)):
        parser.error("status does not accept mutation options")
    if args.action == "uninstall" and (args.replace or args.model_policy is not None):
        parser.error("--replace and --model-policy apply only to install/update")
    adapters = {registry[name]["adapter"] for name in names}
    if args.interactive:
        return names
    if args.replace and "engineering" not in adapters:
        parser.error("--replace requires the engineering adapter")
    if args.backup_modified and not adapters.intersection({"deck", "skill"}):
        parser.error("--backup-modified requires the deck or skill adapter")
    if args.model_policy is not None and ("deck" not in adapters or (args.mode == "skill" and not any(i.kind == "agent" and i.collection == "deck" for i in selected.items))):
        parser.error("--model-policy requires the deck adapter")
    if args.model_policy is not None:
        args.model_policy = args.model_policy.expanduser().resolve()
        if not args.model_policy.is_file():
            parser.error("--model-policy requires an existing JSON file")
    return names


def manager_command(root: Path, entry: dict, args: argparse.Namespace, *, dry_run: bool) -> list[str]:
    adapter = entry["adapter"]
    command = [sys.executable, str(root / entry["path"] / "scripts/manage.py"), args.action]
    command += ["--user"] if args.user else [ADAPTERS[adapter], str(args.project)]
    if dry_run:
        command.append("--dry-run")
    if adapter == "engineering" and args.replace:
        command.append("--replace")
    if adapter in ("deck", "skill") and args.backup_modified:
        command.append("--backup-modified")
    if adapter == "deck":
        if args.model_policy is not None:
            command += ["--model-policy", str(args.model_policy)]
    for item in args.plan.selectors(args.current_collection):
        command += ["--" + item.kind, item.name]
    return command


def execute(root: Path, registry: dict, names: list[str], args: argparse.Namespace) -> int:
    env = os.environ.copy()
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    codex_home = args.codex_home or env.get("CODEX_HOME")
    if codex_home:
        env["CODEX_HOME"] = str(Path(codex_home).expanduser().resolve())

    # Preflight the shared user-level policy before any collection writes.
    if args.user and args.action in ("install", "update"):
        try:
            message = user_agents.preflight(root, env)
        except (OSError, ValueError) as exc:
            print(f"User AGENTS.md preflight failed: {exc}", file=sys.stderr)
            return 1
        if not getattr(args, "from_tui", False):
            print(f"[user AGENTS.md] {message}", flush=True)

    def run(name: str, dry_run: bool) -> int:
        label = "preview" if dry_run else args.action
        quiet = getattr(args, "from_tui", False)
        if not quiet:
            print(f"\n[{name}] {label}", flush=True)
        entry = registry[name]
        args.current_collection = name
        try:
            result = subprocess.run(
                manager_command(root, entry, args, dry_run=dry_run),
                cwd=root / entry["path"], env=env, check=False,
                capture_output=quiet, text=quiet,
            )
        except OSError as exc:
            print(f"Could not run {name}: {exc}", file=sys.stderr)
            return 1
        if quiet:
            if result.returncode:
                print(result.stdout + result.stderr, file=sys.stderr)
            elif not dry_run:
                print(f'[{name}] installed')
                for item in args.plan.items:
                    if item.collection == name:
                        print(f'  {item.key}')
                try:
                    report = json.loads(result.stdout)
                    if report.get('backup'):
                        print(f"  Recovery backup: {report['backup']}")
                    for warning in report.get('warnings', []):
                        print(f'  {warning}')
                except ValueError:
                    for line in result.stdout.splitlines():
                        if 'backup:' in line.lower():
                            print('  ' + line)
        return result.returncode

    # Each manager owns its own transaction. Check all bundles first so an obvious
    # conflict in the second collection does not leave the first one installed.
    if args.action != "status" and not args.dry_run:
        for name in names:
            if run(name, True):
                print(f"Preflight failed for {name}; no collections were changed.", file=sys.stderr)
                return 1

    completed = []
    failed = []
    for name in names:
        if run(name, args.dry_run):
            failed.append(name)
            if args.action != "status":
                print(f"Failed: {name}. Completed before failure: {', '.join(completed) or 'none'}.", file=sys.stderr)
                if completed and not args.dry_run:
                    print("Completed collections remain applied; use the reported per-bundle backups for recovery.", file=sys.stderr)
                return 1
        else:
            completed.append(name)
    if failed:
        print(f"Status failed for: {', '.join(failed)}", file=sys.stderr)
        return 1
    if args.user and args.action in ("install", "update") and not args.dry_run:
        try:
            print(f"[user AGENTS.md] {user_agents.install(root, env)}", flush=True)
            if (user_agents.destination(env).parent / "AGENTS.override.md").is_file():
                print("[user AGENTS.md] Note: AGENTS.override.md takes precedence in Codex.", flush=True)
        except (OSError, ValueError) as exc:
            print(f"User AGENTS.md installation failed: {exc}; completed collections remain installed.", file=sys.stderr)
            return 1
    return 0


def environment(args):
    env = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'}
    if args.codex_home:
        env['CODEX_HOME'] = str(args.codex_home.expanduser().resolve())
    return env


def inspect_items(root, registry, args):
    """Ownership evidence comes from managers; mere presence is never ownership."""
    owned = {}
    errors = []
    relevant = set(args.plan.collections)
    for name, entry in registry.items():
        probe = argparse.Namespace(**vars(args))
        probe.action = 'status'
        probe.current_collection = name
        probe.plan = make_plan(registry, args.catalog, mode='bundle', collections=[name])
        probe.replace = probe.backup_modified = False
        probe.model_policy = None
        result = subprocess.run(manager_command(root, entry, probe, dry_run=False),
                                env=environment(args), capture_output=True, text=True)
        if result.returncode:
            if not relevant or name in relevant:
                errors.append(f'{name}: {result.stderr.strip() or result.stdout.strip()}')
            continue
        try:
            data = json.loads(result.stdout)
        except ValueError:
            if (not relevant or name in relevant) and 'not installed' not in result.stdout.lower():
                errors.append(f'{name}: could not read ownership status')
            continue
        for row in data.get('items', []):
            if row.get('status') != 'NOT_INSTALLED' and row['item'] in {i.key for i in args.catalog}:
                owned[row['item']] = {**row, 'installation_mode': data.get('installation_mode', row.get('installation_mode', 'full'))}
    return owned, errors


def preview(root, registry, args, plan, links):
    args.plan = plan
    owned, errors = inspect_items(root, registry, args)
    target = str(args.project) if args.project else f"user {Path.home()} (Codex: {args.codex_home or os.environ.get('CODEX_HOME') or Path.home() / '.codex'})"
    lines = [f'Target: {target}', f'Mode: {plan.mode}; selected items: {len(plan.items)}']
    if args.dry_run:
        lines.insert(0, 'Preview only (--dry-run): no files will be changed.')
    for item in plan.items:
        row = owned.get(item.key)
        state = f"already installed ({row['status']})" if row else 'addition'
        lines.append(f'{item.collection} / {item.key}: {state}')
    selected = {i.key for i in plan.items}
    for item in plan.items:
        if item.kind == 'skill':
            missing = [name for name in links.get(item.name, ()) if f'agent:{name}' not in selected and
                       (f'agent:{name}' not in owned or owned[f'agent:{name}']['status'] in ('MISSING', 'INVALID_TOML'))]
            if missing:
                lines.append(f'Companions absent for {item.name}: {", ".join(missing)}. Continue with this smaller selection or go back; agents are not added automatically.')
    # Complete every collection's own preflight before allowing confirmation.
    for name in plan.collections:
        args.current_collection = name
        result = subprocess.run(manager_command(root, registry[name], args, dry_run=True),
                                env=environment(args), capture_output=True, text=True)
        if result.returncode:
            errors.append(f'Conflict/preflight failed [{name}]: {result.stderr.strip()} {result.stdout.strip()}')
    if args.user and args.action in ("install", "update"):
        try:
            lines.append("User Codex AGENTS.md: " + user_agents.preflight(root, environment(args)))
        except (OSError, ValueError) as exc:
            errors.append(f"User AGENTS.md preflight failed: {exc}")
    lines.extend(errors)
    return lines, not errors


def main(argv=None, *, root=ROOT):
    try:
        registry = load_bundles(root)
        items = catalog(root, registry)
        links = companions(root, registry, items)
        parser = parser_for(registry)
        args = parser.parse_args(argv)
        args.catalog = items
        args.requested_mode = args.mode
        args.interactive = args.action == 'install' and (args.tui or (args.collection is None and not args.skill and not args.agent and args.mode is None))
        if args.interactive and not (sys.stdin.isatty() and sys.stdout.isatty()):
            parser.error('Interactive installation requires a terminal. Use install engineering --user or install --mode skill --skill investigate --user.')
        names = validate_args(parser, args, registry)
        if args.action == 'list':
            if args.mode == 'skill':
                for item in items:
                    if item.collection in names:
                        print(f'{item.collection} / {item.key}: {item.description}')
            else:
                for name in names:
                    entry = registry[name]
                    version = (root / entry['path'] / 'VERSION').read_text().strip()
                    skills = ', '.join(i.name for i in items if i.collection == name and i.kind == 'skill')
                    print(f"{name} {version}: {skills}\n  {entry['description']}")
            return 0
        if args.interactive:
            def check(plan):
                args.mode = plan.mode
                args.skill = [i.name for i in plan.items if i.kind == 'skill'] if plan.mode == 'skill' else []
                args.agent = [i.name for i in plan.items if i.kind == 'agent'] if plan.mode == 'skill' else []
                args.collection = None
                args.interactive = False
                try:
                    validate_args(parser, args, registry, plan=plan)
                except SystemExit:
                    return ['Selected options do not apply to this selection. Go back and revise it.'], False
                return preview(root, registry, args, plan, links)
            plan = ui.run(registry, items, args, check)
            if plan is None:
                print('Cancelled; no files changed.')
                return 0
            args.plan = plan
            args.from_tui = True
            result = execute(root, registry, list(plan.collections), args)
            if result == 0 and args.dry_run:
                print('Preview complete; no files changed.')
            return result
        args.plan = make_plan(registry, items, mode=args.mode,
                              collections=names if args.mode == 'bundle' else (), skills=args.skill, agents=args.agent)
        if args.action == 'status' and args.mode == 'skill':
            owned, errors = inspect_items(root, registry, args)
            selected = {i.key for i in args.plan.items}
            for key, row in owned.items():
                if not selected or key in selected:
                    print(f"{key}: {row['status']} version={row.get('version', 'unknown')} mode={row.get('installation_mode', 'unknown')}")
            for error in errors:
                print(error, file=sys.stderr)
            return int(bool(errors))
        return execute(root, registry, names, args)
    except (ValueError, OSError) as exc:
        print(f'skills: {exc}', file=sys.stderr)
        return 1
