from argparse import Namespace
import importlib.util
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('standalone_manager', ROOT / 'scripts/manage.py')
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class ManagerTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.project = self.root / 'project with spaces'
        self.project.mkdir()
        self.target = self.project / '.agents/skills/create-deviceshifu'
        self.state_dir = self.project / '.codex/create-deviceshifu-bundle'

    def run_action(self, command, **kw):
        args = dict(command=command, user=False, project=self.project,
                    codex_home=None, dry_run=False, backup_modified=False)
        args.update(kw)
        return m.perform(Namespace(**args))

    def test_malformed_selection_metadata_refused(self):
        self.run_action('install')
        path = self.state_dir / 'state.json'
        original = path.read_text()
        for field, value in [('installation_mode', 'invalid'), ('item_versions', [])]:
            state = json.loads(original)
            state[field] = value
            path.write_text(json.dumps(state))
            with self.assertRaises(ValueError):
                self.run_action('status')
        path.write_text(original)

    def test_selected_install_can_expand_without_losing_edits(self):
        self.run_action('install', skill=['create-deviceshifu'])
        self.assertEqual(self.run_action('status')['installation_mode'], 'selected')
        (self.target / 'SKILL.md').write_text('local edits')
        self.run_action('install', skill=['create-deviceshifu'])
        self.run_action('install')
        self.assertEqual((self.target / 'SKILL.md').read_text(), 'local edits')
        self.assertEqual(self.run_action('status')['installation_mode'], 'full')

    def test_unknown_selectors_never_write(self):
        for selectors in ({'skill':['unknown']}, {'agent':['create-deviceshifu']}):
            with self.assertRaisesRegex(ValueError, 'Unknown'):
                self.run_action('install', **selectors)
        self.assertEqual(list(self.project.iterdir()), [])

    def test_legacy_state_defaults_full(self):
        self.run_action('install')
        path = self.state_dir / 'state.json'
        state = json.loads(path.read_text())
        state.pop('installation_mode')
        state.pop('item_versions')
        state['version'] = '1.0.0'
        path.write_text(json.dumps(state))
        status = self.run_action('status')
        self.assertEqual(status['installation_mode'], 'full')
        self.assertEqual(status['items'][0]['version'], '1.0.0')
        self.run_action('update', skill=['create-deviceshifu'])
        self.assertEqual(self.run_action('status')['installation_mode'], 'full')

    def test_full_lifecycle_installs_only_this_skill(self):
        source = m.snapshot(ROOT / 'skills/create-deviceshifu')
        self.run_action('install')
        self.assertEqual(m.snapshot(self.target), source)
        self.assertEqual([p.name for p in self.target.parent.iterdir()], ['create-deviceshifu'])
        self.assertFalse((self.project / '.codex/agents').exists())
        other = self.target.parent / 'unrelated'
        other.mkdir()
        (other / 'keep.txt').write_text('keep')
        self.assertEqual(self.run_action('status')['status'], 'INSTALLED')
        self.run_action('update')
        self.run_action('uninstall')
        self.assertFalse(self.target.exists())
        self.assertEqual((other / 'keep.txt').read_text(), 'keep')
        self.assertEqual(self.run_action('status')['status'], 'NOT_INSTALLED')

    def test_dry_runs_never_change_files_or_directories(self):
        before = m.snapshot(self.project)
        self.run_action('install', dry_run=True)
        self.assertEqual(m.snapshot(self.project), before)
        self.run_action('install')
        for action in ('update', 'uninstall'):
            before = m.snapshot(self.project)
            self.run_action(action, dry_run=True)
            self.assertEqual(m.snapshot(self.project), before)

    def test_unowned_directory_refused_even_when_identical(self):
        m.restore(self.target, m.snapshot(ROOT / 'skills/create-deviceshifu'))
        before = m.snapshot(self.project)
        with self.assertRaisesRegex(ValueError, 'Unowned'):
            self.run_action('install')
        self.assertEqual(m.snapshot(self.project), before)

    def test_modified_directory_backed_up_only_with_flag(self):
        self.run_action('install')
        (self.target / 'SKILL.md').write_text('custom edit')
        (self.target / 'extra-empty-directory').mkdir()
        before = m.snapshot(self.project)
        for action in ('update', 'uninstall'):
            with self.assertRaisesRegex(ValueError, 'Locally modified'):
                self.run_action(action)
            self.assertEqual(m.snapshot(self.project), before)
        original = m.snapshot(self.target)
        result = self.run_action('update', backup_modified=True)
        self.assertEqual(m.snapshot(Path(result['backup']) / 'skill'), original)
        self.assertEqual(m.snapshot(self.target), m.snapshot(ROOT / 'skills/create-deviceshifu'))

    def test_uninstall_modified_skill_retains_backup(self):
        self.run_action('install')
        (self.target / 'custom.txt').write_text('retain')
        result = self.run_action('uninstall', backup_modified=True)
        self.assertEqual((Path(result['backup']) / 'skill/custom.txt').read_text(), 'retain')
        self.assertFalse(self.target.exists())

    def test_failed_state_write_restores_previous_bytes_and_modes(self):
        self.run_action('install')
        (self.target / 'custom.txt').write_text('retain')
        (self.target / 'custom.txt').chmod(0o600)
        current = m.snapshot(self.target)
        previous = (self.state_dir / 'state.json').read_bytes()
        write = m.write_json

        def fail_state(path, value):
            if path == self.state_dir / 'state.json':
                raise OSError('injected failure')
            return write(path, value)

        with patch.object(m, 'write_json', side_effect=fail_state):
            with self.assertRaisesRegex(OSError, 'injected failure'):
                self.run_action('update', backup_modified=True)
        self.assertEqual(m.snapshot(self.target), current)
        self.assertEqual((self.state_dir / 'state.json').read_bytes(), previous)
        self.assertFalse((self.state_dir / 'operation.lock').exists())

    def test_failed_first_install_removes_skill_and_state(self):
        write = m.write_json

        def fail_state(path, value):
            if path == self.state_dir / 'state.json':
                raise OSError('injected failure')
            return write(path, value)

        with patch.object(m, 'write_json', side_effect=fail_state):
            with self.assertRaises(OSError):
                self.run_action('install')
        self.assertFalse(self.target.exists())
        self.assertFalse((self.state_dir / 'state.json').exists())

    def test_symlinked_skill_or_state_parent_refused(self):
        outside = self.root / 'outside'
        outside.mkdir()
        (self.project / '.agents').symlink_to(outside, target_is_directory=True)
        with self.assertRaisesRegex(ValueError, 'symlink'):
            self.run_action('install')
        self.assertEqual(list(outside.iterdir()), [])
        (self.project / '.agents').unlink()
        (self.project / '.codex').symlink_to(outside, target_is_directory=True)
        with self.assertRaisesRegex(ValueError, 'symlink'):
            self.run_action('install')
        self.assertEqual(list(outside.iterdir()), [])

    def test_tampered_ownership_refused(self):
        self.run_action('install')
        path = self.state_dir / 'state.json'
        state = json.loads(path.read_text())
        state['target'] = str(self.root / 'outside')
        path.write_text(json.dumps(state))
        before = m.snapshot(self.project)
        with self.assertRaisesRegex(ValueError, 'ownership'):
            self.run_action('uninstall')
        self.assertEqual(m.snapshot(self.project), before)

    def test_engineering_ownership_blocks_even_if_skill_missing(self):
        path = self.project / '.codex/skillbundle/state.json'
        path.parent.mkdir(parents=True)
        path.write_text(json.dumps({'managed': {'skill:create-deviceshifu': {}}}))
        before = m.snapshot(self.project)
        with self.assertRaisesRegex(ValueError, 'Engineering still owns'):
            self.run_action('install')
        self.assertEqual(m.snapshot(self.project), before)

    def test_user_scope_and_custom_codex_home(self):
        home = self.root / 'home'
        home.mkdir()
        codex = self.root / 'custom codex'
        with patch.dict(os.environ, {'HOME': str(home), 'CODEX_HOME': str(codex)}):
            self.run_action('install', user=True, project=None)
            self.assertTrue((home / '.agents/skills/create-deviceshifu/SKILL.md').exists())
            self.assertTrue((codex / 'create-deviceshifu-bundle/state.json').exists())
            self.assertFalse((codex / 'agents').exists())
            self.run_action('uninstall', user=True, project=None)
            explicit = self.root / 'explicit codex'
            self.run_action('install', user=True, project=None, codex_home=explicit)
            self.assertTrue((explicit / 'create-deviceshifu-bundle/state.json').exists())

    def test_installer_lock_refuses_overlapping_operation(self):
        self.run_action('install')
        lock = self.state_dir / 'operation.lock'
        lock.write_text('busy')
        before = m.snapshot(self.project)
        with self.assertRaises(FileExistsError):
            self.run_action('update')
        self.assertEqual(m.snapshot(self.project), before)


if __name__ == '__main__':
    unittest.main()
