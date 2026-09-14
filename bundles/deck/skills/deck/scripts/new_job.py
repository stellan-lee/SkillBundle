#!/usr/bin/env python3
"""Create a small job workspace. Never modifies input files or installs tools."""
from __future__ import annotations
import argparse
from datetime import datetime, timezone
from pathlib import Path
import sys
from common import read_json, write_json, sha256, skill_root


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('job', help='New project-local job directory, e.g. .deck/proposal-01')
    p.add_argument('--mode', choices=['create', 'revise', 'review'], default='create')
    p.add_argument('--input', action='append', default=[])
    p.add_argument('--profile', choices=['product-first', 'css-approved'], default='product-first')
    args = p.parse_args()
    job = Path(args.job).resolve()
    if job.exists():
        raise ValueError(f'Job already exists; resume it instead: {job}')
    inputs = []
    for filename in args.input:
        src = Path(filename).resolve(strict=True)
        if not src.is_file():
            raise ValueError(f'Input must be a file: {src}')
        inputs.append({'path': str(src), 'sha256': sha256(src), 'role': 'unclassified'})
    # Resolve all inputs before creating anything.
    for folder in ('data', 'assets', 'source', 'renders', 'reviews', 'output'):
        (job / folder).mkdir(parents=True, exist_ok=True)
    brief = read_json(skill_root() / 'templates/brief.example.json')
    brief.update({'job_id': job.name, 'mode': args.mode, 'profile': args.profile})
    write_json(job / 'brief.json', brief)
    write_json(job / 'slides.json', {'slides': []})
    write_json(job / 'sources.json', {'sources': []})
    write_json(job / 'inputs.json', {'created_at': datetime.now(timezone.utc).isoformat(), 'files': inputs})
    write_json(job / 'status.json', {'stage': 'intake', 'status': 'needs_brief', 'note': 'Template created, not an approved production brief.'})
    print(job)
    return 0


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except (ValueError, OSError) as exc:
        print(f'ERROR: {exc}', file=sys.stderr)
        raise SystemExit(2)
