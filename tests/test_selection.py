"""Exact public selections and terminal interactions in isolated scopes."""
import importlib
import json
import os
from pathlib import Path
import pty
import select
import shutil
import subprocess
import sys
import tempfile
import termios
import time
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from skillbundle.catalog import catalog, companions, make_plan
from skillbundle.cli import load_bundles

class SelectionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='selection test ')
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name).resolve()
        self.home = self.base / 'home'; self.home.mkdir()
        self.project = self.base / 'project space'; self.project.mkdir()
        self.env = {**os.environ, 'HOME': str(self.home), 'CODEX_HOME': str(self.home / '.codex'), 'PYTHONDONTWRITEBYTECODE': '1'}
        self.registry = load_bundles(ROOT)
        self.items = catalog(ROOT, self.registry)

    def call(self, *args, ok=True):
        result = subprocess.run([sys.executable, str(ROOT / 'skills'), *args, '--project', str(self.project)], env=self.env, capture_output=True, text=True)
        self.assertEqual(result.returncode == 0, ok, result.stdout + result.stderr)
        return result

    def paths(self):
        return ({p.name for p in (self.project / '.agents/skills').glob('*')},
                {p.stem for p in (self.project / '.codex/agents').glob('*.toml')})

    def test_catalog_names_and_folded_description(self):
        self.assertEqual(len(self.items), 27)
        self.assertEqual(len({i.key for i in self.items}), 27)
        shifu = next(i for i in self.items if i.name == 'create-deviceshifu')
        self.assertGreater(len(shifu.description), 20)
        self.assertFalse(any(i.name == 'openai' for i in self.items))
        links = companions(ROOT, self.registry, self.items)
        self.assertIn('code_reviewer', links['deliver-pr'])
        self.assertEqual(links['create-deviceshifu'], ('implementer','contract_analyst','code_reviewer'))

    def test_catalog_rejects_duplicate_agent_and_escape(self):
        bad = {**self.registry, 'copy': self.registry['engineering']}
        with self.assertRaisesRegex(ValueError, 'Ambiguous'):
            catalog(ROOT, bad)
        bad = {'engineering': {**self.registry['engineering'], 'agents_dir': '../deck/agents'}}
        with self.assertRaisesRegex(ValueError, 'agents_dir'):
            catalog(ROOT, bad)

    def test_plan_is_immutable_exact_and_grouped(self):
        plan = make_plan(self.registry, self.items, mode='skill', skills=['deck-review','investigate','investigate'], agents=['repo_mapper'])
        self.assertEqual(plan.collections, ('engineering', 'deck'))
        self.assertEqual(len(plan.items), 3)
        self.assertEqual(len(plan.selectors('engineering')), 2)
        with self.assertRaises(AttributeError): plan.mode = 'bundle'
        with self.assertRaisesRegex(ValueError, 'Unknown'):
            make_plan(self.registry, self.items, mode='skill', agents=['openai'])

    def test_exact_cross_collection_lifecycle(self):
        self.call('install', '--mode', 'skill', '--skill', 'investigate', '--skill', 'deck-review')
        self.assertEqual(self.paths(), ({'investigate','deck-review'}, set()))
        self.call('install', '--mode', 'skill', '--agent', 'repo_mapper', '--agent', 'deck_visual_reviewer')
        self.assertEqual(self.paths(), ({'investigate','deck-review'}, {'repo_mapper','deck_visual_reviewer'}))
        self.call('update', '--mode', 'skill', '--skill', 'investigate')
        self.call('uninstall', '--mode', 'skill', '--agent', 'repo_mapper')
        self.assertEqual(self.paths()[1], {'deck_visual_reviewer'})
        self.call('install', 'engineering')
        self.assertIn('deliver-pr', self.paths()[0])
        self.assertEqual(len(self.paths()[1]), 19)
        status = self.call('status', '--mode', 'skill').stdout
        self.assertIn('skill:investigate', status)
        self.assertNotIn('skill:deck:', status)

    def test_invalid_selections_and_all_preflight_write_nothing(self):
        for flags in [('--mode','skill'), ('engineering','--skill','investigate'), ('--mode','bundle','--agent','repo_mapper'), ('--agent','unknown')]:
            self.call('install', *flags, ok=False)
        collision = self.project / '.agents/skills/deck-review'
        collision.mkdir(parents=True); (collision/'SKILL.md').write_text('Unowned')
        self.call('install', '--mode','skill','--skill','investigate','--skill','deck-review',ok=False)
        self.assertFalse((self.project/'.agents/skills/investigate').exists())
        self.assertFalse((self.project/'.codex').exists())

    def test_non_tty_explicit_and_implicit_refused(self):
        self.call('install', ok=False)
        self.call('install', '--tui', ok=False)
        self.call('install', '--mode', 'bundle', ok=False)
        self.call('install', '--mode', 'bundle', '--dry-run', ok=False)
        self.assertEqual(list(self.project.iterdir()), [])

    def terminal(self, term='dumb', extra=()):
        master, slave = pty.openpty()
        initial = termios.tcgetattr(slave)
        process = subprocess.Popen([sys.executable, str(ROOT/'skills'), 'install', '--project', str(self.project), *extra], stdin=slave, stdout=slave, stderr=slave, env={**self.env,'TERM':term})
        self.addCleanup(lambda: process.poll() is None and process.kill())
        self.addCleanup(os.close, master); self.addCleanup(os.close, slave)
        class Session:
            output = b''
            def expect(inner, text):
                end = time.monotonic()+15
                wanted = text.encode()
                while wanted not in inner.output:
                    if time.monotonic()>end: raise AssertionError(f'Timed out waiting for {text}: {inner.output!r}')
                    ready,_,_=select.select([master],[],[],max(0,end-time.monotonic()))
                    if ready:
                        try: chunk=os.read(master,65536)
                        except OSError: chunk=b''
                        if not chunk: raise AssertionError(f'EOF waiting for {text}: {inner.output!r}')
                        inner.output += chunk
                inner.output = inner.output.split(wanted,1)[1]
            def send(inner, value):
                if value == b'\x03':
                    import signal
                    os.kill(process.pid, signal.SIGINT)
                else:
                    os.write(master,value)
            def resize(inner):
                import fcntl, signal, struct
                fcntl.ioctl(slave, termios.TIOCSWINSZ, struct.pack('HHHH', 30, 100, 0, 0))
                os.kill(process.pid, signal.SIGWINCH)
            def finish(inner):
                end = time.monotonic()+15
                while process.poll() is None:
                    if time.monotonic()>end: raise AssertionError(f'Terminal process did not finish: {inner.output!r}')
                    ready,_,_=select.select([master],[],[],0.1)
                    if ready: inner.output += os.read(master,65536)
                process.wait(timeout=1)
                if process.returncode: raise AssertionError(f'Exit {process.returncode}: {inner.output}')
                restored = termios.tcgetattr(slave)
                # macOS marks pending retyped input internally after canonical restore.
                restored[3] &= ~getattr(termios, 'PENDIN', 0)
                initial[3] &= ~getattr(termios, 'PENDIN', 0)
                if restored != initial: raise AssertionError('Terminal settings not restored')
        return Session()

    def test_numbered_pty_cross_collection_search_preserves_selection(self):
        session=self.terminal()
        session.expect('Installation mode'); session.send(b'2\n')
        session.expect('Select skills and subagents')
        idx = lambda name: next(n+1 for n,i in enumerate(self.items) if i.name==name)
        session.send(f'{idx("investigate")}\n'.encode()); session.expect('selected: 1')
        session.send(b'/deck-review\n'); session.expect('skill: deck-review')
        session.send(f'{idx("deck-review")}\n'.encode());session.expect('selected: 2')
        session.send(b'\n');session.expect('Install exactly this selection?');session.send(b'y\n');session.finish()
        self.assertEqual(self.paths(), ({'investigate','deck-review'},set()))

    def test_numbered_pty_agents_only_and_back(self):
        session=self.terminal()
        session.expect('Installation mode');session.send(b'2\n');session.expect('Select skills and subagents')
        n=next(n+1 for n,i in enumerate(self.items) if i.name=='repo_mapper')
        session.send(f'{n}\n\n'.encode());session.expect('Install exactly this selection?');session.send(b'b\n')
        session.expect('selected: 1');session.send(b'\n');session.expect('Install exactly this selection?');session.send(b'y\n');session.finish()
        self.assertEqual(self.paths(),(set(),{'repo_mapper'}))

    def test_numbered_pty_bundle(self):
        session=self.terminal();session.expect('Installation mode');session.send(b'1\n')
        session.expect('Select bundles');session.send(b'3\n\n');session.expect('Install exactly this selection?');session.send(b'y\n');session.finish()
        self.assertEqual(self.paths(),({'create-deviceshifu'},set()))

    def test_numbered_pty_bundle_subset_options_use_exact_selection(self):
        policy = self.base / 'models.json'
        policy.write_text('{"deck_visual_reviewer": {"model": "gpt-5.5"}}')
        cases = [
            (('--replace',), b'2 3\n\n', False),
            (('--model-policy', str(policy)), b'1 3\n\n', False),
            (('--replace',), b'1 3\n\n', True),
            (('--model-policy', str(policy)), b'2 3\n\n', True),
        ]
        for flags, selection, valid in cases:
            with self.subTest(flags=flags, selection=selection):
                session = self.terminal(extra=('--dry-run', *flags))
                session.expect('Installation mode'); session.send(b'1\n')
                session.expect('Select bundles'); session.send(selection)
                if valid:
                    session.expect('Preview only (--dry-run): no files will be changed.')
                    session.expect('Finish preview without changes?'); session.send(b'y\n')
                    session.expect('Preview complete; no files changed.')
                else:
                    session.expect('Selected options do not apply to this selection.')
                    session.send(b'q\n')
                    session.expect('Cancelled; no files changed.')
                session.finish()
                self.assertEqual(list(self.project.iterdir()), [])
                self.assertEqual(list(self.home.iterdir()), [])

    def test_numbered_pty_missing_owned_companion_notice(self):
        self.call('install', '--mode', 'skill', '--agent', 'deck_source_analyst', '--agent', 'deck_visual_reviewer')
        agents = self.project / '.codex/agents'
        (agents / 'deck_visual_reviewer.toml').unlink()
        source = agents / 'deck_source_analyst.toml'
        source.write_text(source.read_text() + '\n# local customization\n')
        session = self.terminal(extra=('--dry-run',))
        session.expect('Installation mode'); session.send(b'2\n')
        session.expect('Select skills and subagents')
        n = next(n + 1 for n, item in enumerate(self.items) if item.name == 'deck-review')
        session.send(f'{n}\n\n'.encode())
        session.expect('Companions absent for deck-review: deck_visual_reviewer.')
        session.expect('Finish preview without changes?'); session.send(b'q\n'); session.finish()
        self.assertFalse((self.project / '.agents/skills/deck-review').exists())
        self.assertFalse((agents / 'deck_visual_reviewer.toml').exists())
        self.assertTrue(source.read_text().endswith('# local customization\n'))

    def test_numbered_pty_dry_run_reports_no_changes(self):
        session = self.terminal(extra=('--dry-run',))
        session.expect('Installation mode'); session.send(b'1\n')
        session.expect('Select bundles'); session.send(b'3\n\n')
        session.expect('Preview only (--dry-run): no files will be changed.')
        session.expect('Finish preview without changes?'); session.send(b'y\n')
        session.expect('Preview complete; no files changed.'); session.finish()
        self.assertEqual(list(self.project.iterdir()), [])
        self.assertEqual(list(self.home.iterdir()), [])

    def test_numbered_pty_eof_and_curses_cancel_restore_terminal(self):
        session=self.terminal();session.expect('Installation mode');session.send(b'\x04');session.finish()
        session=self.terminal('xterm');session.expect('Installation mode');session.send(b'\x03');session.finish()
        self.assertEqual(list(self.project.iterdir()),[])

    def test_curses_pty_skill_search_resize_and_confirm(self):
        session=self.terminal('xterm')
        session.expect('Installation mode');session.send(b'j\n');session.expect('Select skills and subagents')
        session.send(b'/investigate\n \n')
        session.expect('Review exact installation');session.resize();session.send(b'y');session.finish()
        self.assertEqual(self.paths(),({'investigate'},set()))

if __name__ == '__main__': unittest.main()
