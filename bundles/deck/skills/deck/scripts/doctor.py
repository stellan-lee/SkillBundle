#!/usr/bin/env python3
"""Report capabilities without installing anything or reading credentials."""
from __future__ import annotations
import argparse
import importlib.metadata
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys


def office_executable():
    for name in ('soffice', 'libreoffice'):
        if p := shutil.which(name):
            return p
    p = Path('/Applications/LibreOffice.app/Contents/MacOS/soffice')
    return str(p) if p.is_file() else None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--json', action='store_true')
    args = parser.parse_args()
    packages = {'pptx': 'python-pptx', 'lxml': 'lxml', 'PIL': 'Pillow', 'fitz': 'PyMuPDF', 'jsonschema': 'jsonschema'}
    result = {'python': sys.version.split()[0], 'python_ok': sys.version_info >= (3, 11),
              'python_modules': {}, 'executables': {}, 'node_modules': {},
              'note': 'Capability inventory only; does not establish Codex model access, agent discovery, font parity or visual quality.'}
    for module, distribution in packages.items():
        found = importlib.util.find_spec(module) is not None
        try:
            version = importlib.metadata.version(distribution) if found else None
        except importlib.metadata.PackageNotFoundError:
            version = None
        result['python_modules'][module] = {'available': found, 'version': version}
    for exe in ('node', 'npm', 'codex', 'fc-list'):
        result['executables'][exe] = shutil.which(exe)
    result['executables']['soffice'] = office_executable()
    if node := result['executables']['node']:
        for module in ('pptxgenjs', 'playwright'):
            script = f'try{{console.log(require.resolve({json.dumps(module)}))}}catch(e){{process.exit(2)}}'
            proc = subprocess.run([node, '-e', script], capture_output=True, text=True, timeout=15)
            result['node_modules'][module] = {'available': proc.returncode == 0, 'path': proc.stdout.strip() or None}
    else:
        result['node_modules'] = {m: {'available': False, 'path': None} for m in ('pptxgenjs', 'playwright')}
    result['capabilities'] = {
        'pptx_inspection': True,
        'exact_xml_patch': result['python_modules']['lxml']['available'],
        'pdf_page_render': result['python_modules']['fitz']['available'],
        'pptx_to_pdf': bool(result['executables']['soffice']),
        'browser_package_available': result['node_modules']['playwright']['available'],
        'codex_binary_available': bool(result['executables']['codex'])
    }
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"Python {result['python']} (requires 3.11+)")
        for k, v in result['capabilities'].items():
            print(f"{k:29} {'available' if v else 'missing'}")
        print('Playwright also needs a locally installed browser. No automatic install was performed.')
        print('Run from the job directory to test its locally installed Node dependencies.')
    return 0 if result['python_ok'] else 2


if __name__ == '__main__':
    raise SystemExit(main())
