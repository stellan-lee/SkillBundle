from argparse import Namespace
from contextlib import redirect_stdout
import importlib.util
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('deck_selective_manager', ROOT / 'scripts/manage.py')
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class SelectiveInstallTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.project = Path(temporary.name).resolve()
        self.state_path = self.project / '.codex/deck-bundle/state.json'

    def run_action(self, command, **kwargs):
        args = dict(command=command, user=False, project=self.project, codex_home=None,
                    dry_run=False, backup_modified=False, model_policy=None, skill=[], agent=[])
        args.update(kwargs)
        output = io.StringIO()
        with redirect_stdout(output):
            m.perform(Namespace(**args))
        return output.getvalue()

    def state(self):
        return json.loads(self.state_path.read_text())

    def test_status_distinguishes_missing_from_modified_items(self):
        self.run_action('install', agent=['deck_source_analyst', 'deck_visual_reviewer'])
        agents = self.project / '.codex/agents'
        (agents / 'deck_visual_reviewer.toml').unlink()
        (agents / 'deck_source_analyst.toml').write_text('local edit')
        status = json.loads(self.run_action('status'))
        rows = {row['item']: row for row in status['items']}
        self.assertEqual(rows['agent:deck_visual_reviewer']['status'], 'MISSING')
        self.assertEqual(rows['agent:deck_source_analyst']['status'], 'MODIFIED')
        self.assertEqual(status['missing'], ['agents/deck_visual_reviewer.toml'])
        self.assertEqual(status['modified'], ['agents/deck_source_analyst.toml'])

    def test_malformed_selection_metadata_refused(self):
        self.run_action('install')
        path = self.state_path
        original = path.read_text()
        for field, value in [('installation_mode', 'invalid'), ('item_versions', [])]:
            state = json.loads(original)
            state[field] = value
            path.write_text(json.dumps(state))
            with self.assertRaises(ValueError):
                self.run_action('status')
        path.write_text(original)

    def test_partial_add_update_remove_and_full_expansion(self):
        self.run_action('install', skill=['deck-review'])
        self.assertEqual(set(self.state()['item_versions']), {'skill:deck-review'})
        self.assertFalse((self.project / '.codex/agents').exists())
        self.run_action('update')
        self.assertEqual(set(self.state()['item_versions']), {'skill:deck-review'})
        skill = self.project / '.agents/skills/deck-review/SKILL.md'
        skill.write_text('local edits')
        original = self.state()['files'].copy()
        self.run_action('install', agent=['deck_visual_reviewer'])
        for key, meta in original.items():
            self.assertEqual(self.state()['files'][key], meta)
        self.run_action('install')
        self.assertEqual(skill.read_text(), 'local edits')
        self.assertEqual(self.state()['installation_mode'], 'full')
        self.assertEqual(set(self.state()['item_versions']), m.all_items())
        self.run_action('uninstall', agent=['deck_visual_reviewer'])
        self.assertEqual(skill.read_text(), 'local edits')
        self.assertEqual(self.state()['installation_mode'], 'selected')
        self.run_action('uninstall', backup_modified=True)
        self.assertFalse(self.state_path.exists())
        self.assertTrue((self.state_path.parent / 'backups').is_dir())

    def test_mixed_versions_and_unselected_policy_metadata_preserved(self):
        policy = self.project / 'policy.json'
        policy.write_text(json.dumps({'deck_source_analyst': {'model': 'example-model'}}))
        self.run_action('install', agent=['deck_source_analyst'], model_policy=str(policy))
        state = self.state()
        state['version'] = '0.9.0'
        state['item_versions']['agent:deck_source_analyst'] = '0.9.0'
        key = 'agents/deck_source_analyst.toml'
        state['files'][key]['original_evidence'] = 'retain'
        self.state_path.write_text(json.dumps(state))
        self.run_action('install', agent=['deck_visual_reviewer'])
        self.run_action('update', agent=['deck_visual_reviewer'])
        next_state = self.state()
        self.assertEqual(next_state['files'][key], state['files'][key])
        self.assertEqual(next_state['model_policy']['deck_source_analyst'], state['model_policy']['deck_source_analyst'])
        self.assertEqual(next_state['model_policy']['deck_visual_reviewer'],
                         {'model':'gpt-6.1-sol','model_reasoning_effort':'high'})
        self.assertEqual(next_state['item_versions']['agent:deck_source_analyst'], '0.9.0')
        rows = json.loads(self.run_action('status'))['items']
        self.assertEqual(next(row for row in rows if row['item']=='agent:deck_source_analyst')['version'], '0.9.0')

    def test_unknown_and_uninstalled_selection_write_nothing(self):
        for kwargs in ({'skill':['typo']}, {'agent':['typo']}):
            with self.assertRaisesRegex(ValueError, 'Unknown'):
                self.run_action('install', **kwargs)
        self.assertEqual(list(self.project.iterdir()), [])
        self.run_action('install', skill=['deck-review'])
        before = self.state_path.read_bytes()
        with self.assertRaisesRegex(ValueError, 'not installed'):
            self.run_action('update', agent=['deck_visual_reviewer'])
        self.assertEqual(self.state_path.read_bytes(), before)

    def test_additive_install_keeps_managed_edits_and_state(self):
        self.run_action('install', skill=['deck-review'])
        target = self.project / '.agents/skills/deck-review/SKILL.md'
        target.write_text('custom')
        before = self.state_path.read_bytes()
        self.run_action('install', skill=['deck-review'])
        self.assertEqual(target.read_text(), 'custom')
        self.assertEqual(self.state_path.read_bytes(), before)

    def test_old_state_defaults_full_and_initial_item_versions(self):
        self.run_action('install')
        state = self.state()
        state.pop('installation_mode')
        state.pop('item_versions')
        state['version'] = '1.0.0'
        self.state_path.write_text(json.dumps(state))
        self.run_action('update', agent=['deck_visual_reviewer'])
        self.assertEqual(self.state()['installation_mode'], 'full')
        self.assertEqual(self.state()['item_versions']['skill:deck'], '1.0.0')
        self.run_action('update')
        self.assertEqual(set(self.state()['item_versions']), m.all_items())

    def test_rollback_restores_selected_files_and_exact_state(self):
        self.run_action('install', agent=['deck_visual_reviewer'])
        before = self.state_path.read_bytes()
        target = self.project / '.codex/agents/deck_visual_reviewer.toml'
        target.write_text('local')
        original_atomic = m.atomic
        failed = False
        def fail_state_once(path, data):
            nonlocal failed
            if path == self.state_path and not failed:
                failed = True
                raise OSError('injected state write failure')
            return original_atomic(path, data)
        with patch.object(m, 'atomic', side_effect=fail_state_once):
            with self.assertRaisesRegex(OSError, 'injected'):
                self.run_action('update', agent=['deck_visual_reviewer'], backup_modified=True)
        self.assertEqual(target.read_text(), 'local')
        self.assertEqual(self.state_path.read_bytes(), before)
        self.assertFalse((self.state_path.parent/'operation.lock').exists())

    def test_selected_payload_does_not_read_unrelated_sources(self):
        original = m.BUNDLE
        with tempfile.TemporaryDirectory() as source_dir:
            source = Path(source_dir)
            (source/'agents').mkdir()
            name = 'deck_visual_reviewer.toml'
            (source/'agents'/name).write_bytes((original/'agents'/name).read_bytes())
            (source/'VERSION').write_text('1.1.0')
            with patch.object(m, 'BUNDLE', source):
                self.run_action('install', agent=['deck_visual_reviewer'])
        self.assertEqual(set(self.state()['files']), {'agents/deck_visual_reviewer.toml'})

    def test_unselected_policy_override_rejected(self):
        policy = self.project / 'policy.json'
        policy.write_text(json.dumps({'deck_source_analyst': {'model':'example'}}))
        with self.assertRaisesRegex(ValueError, 'unselected'):
            self.run_action('install', agent=['deck_visual_reviewer'], model_policy=str(policy))
        self.assertFalse(self.state_path.exists())
