from __future__ import annotations
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'scripts'))
import manage as m
from validate import validate


class BundleTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.home = Path(self.tmp.name).resolve()/'home'
        self.home.mkdir()
        self.layout = m.layout_for(self.home)

    def call(self, action, **kw):
        args = dict(source=ROOT, home=self.home)
        args.update(kw)
        return m.run(action, **args)

    def install(self, **kw):
        return self.call('install', **kw)

    def put(self, path, text):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def source_copy(self):
        dest = Path(self.tmp.name)/'release'
        shutil.copytree(ROOT, dest, ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
        return dest

    def load_state(self):
        return json.loads(self.layout.state.read_text())

    def save_state(self, value):
        self.layout.state.write_text(json.dumps(value))
        self.layout.state.chmod(0o600)

    def owned_snapshot(self):
        return {key: m.fingerprint(m.snapshot(path)) for key,path in self.layout.slots().items()} | {'state': m.fingerprint(m.snapshot(self.layout.state))}

    def make_legacy(self, original=False):
        labels = {**{'skill-'+n:'skill:'+n for n in m.SKILLS}, **{'agent-'+n:'agent:'+n for n in m.BASE_ROLES}, 'support':'legacy-support'}
        origins = {}
        slots = self.layout.slots()
        for label,key in labels.items():
            path = slots[key]
            if key.startswith('skill:'):
                self.put(path/'SKILL.md', 'Legacy '+key+'\n')
            elif key == 'legacy-support':
                self.put(path/'subagents/routing.toml', 'policy_version = 1\n')
                self.put(path/'scripts/route.py', '# old routing helper\n')
            else:
                self.put(path, 'name = "'+key.split(':')[1]+'"\n')
        if original:
            saved = self.layout.codex/'skillbundle-v3-backups/original/skill-investigate'
            self.put(saved/'SKILL.md','Before ANY bundle\n')
            origins[str(slots['skill:investigate'])] = str(saved)
        state = {'schema':1, 'bundle_version':'3.1.0', 'managed':[
            {'label':label, 'destination':str(slots[key]), 'digest':'0'*64} for label,key in labels.items()
        ], 'origin_restore':origins}
        self.put(self.layout.legacy_state,json.dumps(state))
        return state

    def test_static_validation(self):
        result = validate(ROOT)
        self.assertEqual(result['status'],'PASS',result['errors'])

    def test_native_defaults_and_deep_variants(self):
        for name in m.ROLES:
            data = tomllib.loads((ROOT/'subagents'/f'{name}.toml').read_text())
            self.assertIn('model',data)
            self.assertIn('model_reasoning_effort',data)
            if name.endswith('_deep'):
                base = tomllib.loads((ROOT/'subagents'/f'{name.removesuffix("_deep")}.toml').read_text())
                self.assertEqual(data['developer_instructions'],base['developer_instructions'])
                self.assertEqual(data['sandbox_mode'],base['sandbox_mode'])

    def test_install_native_targets_and_no_config_writes(self):
        config=self.layout.codex/'config.toml'; agents=self.home/'AGENTS.md'
        self.put(config,'model = "keep-this-model"\n')
        self.put(agents,'Keep instructions\n')
        r=self.install()
        self.assertEqual(len(list((self.layout.codex/'agents').glob('*.toml'))),18)
        self.assertEqual(config.read_text(),'model = "keep-this-model"\n')
        self.assertEqual(agents.read_text(),'Keep instructions\n')
        self.assertTrue((self.layout.codex/'skillbundle/manage.py').is_file())
        self.assertFalse((self.layout.codex/'skillbundle-v3').exists())
        self.assertFalse(r['config_modified'])

    def test_idempotent_install_does_not_create_another_backup(self):
        self.install()
        old = set(self.layout.backup_root.iterdir())
        self.assertEqual(self.install()['status'],'NO_CHANGE')
        self.assertEqual(set(self.layout.backup_root.iterdir()),old)

    def test_update_without_state_does_not_claim_existing_files(self):
        dest=self.layout.skills/'investigate/SKILL.md';self.put(dest,'unrelated')
        with self.assertRaises(ValueError): self.call('update')
        self.assertEqual(dest.read_text(),'unrelated')

    def test_uninstall_without_state_does_not_guess_ownership(self):
        dest=self.layout.slots()['agent:implementer'];self.put(dest,'unrelated')
        self.assertEqual(self.call('uninstall')['status'],'NOT_INSTALLED')
        self.assertEqual(dest.read_text(),'unrelated')

    def test_fresh_dry_run_writes_nothing(self):
        self.assertEqual(self.install(dry_run=True)['status'],'DRY_RUN')
        self.assertEqual(list(self.home.iterdir()),[])

    def test_conflict_requires_replace(self):
        p=self.layout.slots()['agent:repo_mapper'];self.put(p,'original')
        with self.assertRaises(ValueError): self.install()
        self.assertEqual(p.read_text(),'original')

    def test_replace_then_uninstall_restores_original(self):
        p=self.layout.skills/'investigate/SKILL.md';self.put(p,'original\n')
        self.install(replace=True);self.call('uninstall')
        self.assertEqual(p.read_text(),'original\n')
        self.assertFalse(self.layout.state.exists())

    def test_identical_preexisting_file_is_restored_not_deleted(self):
        p=self.layout.slots()['agent:repo_mapper'];p.parent.mkdir(parents=True)
        shutil.copy2(ROOT/'subagents/repo_mapper.toml',p)
        original=p.read_bytes()
        self.install();self.call('uninstall')
        self.assertEqual(p.read_bytes(),original)

    def test_missing_managed_item_still_restores_original(self):
        p=self.layout.slots()['agent:repo_mapper'];self.put(p,'original')
        self.install(replace=True);p.unlink();self.call('uninstall')
        self.assertEqual(p.read_text(),'original')

    def test_update_backs_up_local_role_edit(self):
        self.install();p=self.layout.slots()['agent:implementer']
        self.put(p,'# local preference\nmodel="custom"\n')
        result=self.call('update')
        self.assertIn('gpt-5.6-terra',p.read_text())
        saved=Path(result['backup'])/'objects/agent-implementer'
        self.assertIn('local preference',saved.read_text())

    def test_status_reports_modified_missing_and_configured_models(self):
        self.install();self.layout.slots()['agent:repo_mapper'].unlink()
        p=self.layout.slots()['agent:implementer'];self.put(p,p.read_text()+'\n# edit\n')
        rows={v['item']:v for v in self.call('status')['items']}
        self.assertEqual(rows['agent:repo_mapper']['status'],'MISSING')
        self.assertEqual(rows['agent:implementer']['status'],'MODIFIED')
        self.assertEqual(rows['agent:code_reviewer']['configured_model'],'gpt-6-astra')

    def test_uninstall_backs_up_local_modification(self):
        self.install();p=self.layout.slots()['agent:implementer'];self.put(p,'my edit')
        r=self.call('uninstall')
        self.assertEqual((Path(r['backup'])/'objects/agent-implementer').read_text(),'my edit')
        self.assertFalse(p.exists())

    def test_update_preserves_original_across_versions(self):
        p=self.layout.slots()['agent:implementer'];self.put(p,'pre-bundle')
        self.install(replace=True)
        src=self.source_copy();(src/'VERSION').write_text('4.0.1\n')
        self.call('update',source=src);self.call('uninstall')
        self.assertEqual(p.read_text(),'pre-bundle')

    def test_noop_update(self):
        self.install();self.assertEqual(self.call('update')['status'],'NO_CHANGE')

    def test_uninstall_dry_run_does_not_change_any_bytes(self):
        self.install();before=m.fingerprint(m.snapshot(self.home))
        self.call('uninstall',dry_run=True)
        self.assertEqual(m.fingerprint(m.snapshot(self.home)),before)

    def test_update_dry_run_does_not_change_any_bytes(self):
        self.install();p=self.layout.slots()['agent:implementer'];self.put(p,'local edit')
        before=m.fingerprint(m.snapshot(self.home));self.call('update',dry_run=True)
        self.assertEqual(m.fingerprint(m.snapshot(self.home)),before)

    def test_target_scope_repo(self):
        repo=Path(self.tmp.name)/'repo';repo.mkdir()
        self.call('install',repo=repo)
        self.assertTrue((repo/'.codex/agents/implementer.toml').exists())
        self.assertFalse((self.home/'.codex').exists())
        self.call('uninstall',repo=repo)
        self.assertFalse((repo/'.agents/skills/investigate').exists())

    def test_custom_codex_home(self):
        other=Path(self.tmp.name)/'custom-codex'
        self.install(codex_home=other)
        self.assertTrue((other/'agents/implementer.toml').exists())
        self.assertTrue((self.home/'.agents/skills/investigate/SKILL.md').exists())
        self.assertFalse((self.home/'.codex').exists())

    def test_source_role_symlink_refused(self):
        src=self.source_copy();p=src/'subagents/implementer.toml';p.unlink()
        p.symlink_to(ROOT/'subagents/implementer.toml')
        with self.assertRaises(ValueError): self.install(source=src)
        self.assertFalse(self.layout.state.exists())

    def test_managed_file_symlink_refused(self):
        out=Path(self.tmp.name)/'outside';self.put(out,'keep')
        p=self.layout.slots()['agent:implementer'];p.parent.mkdir(parents=True);p.symlink_to(out)
        with self.assertRaises(ValueError): self.install(replace=True)
        self.assertEqual(out.read_text(),'keep')

    def test_parent_symlink_refused(self):
        out=Path(self.tmp.name)/'outside';out.mkdir()
        (self.home/'.agents').symlink_to(out,target_is_directory=True)
        with self.assertRaises(ValueError): self.install()
        self.assertEqual(list(out.iterdir()),[])

    def test_backup_symlink_refused(self):
        out=Path(self.tmp.name)/'outside';out.mkdir()
        self.layout.codex.mkdir(parents=True);self.layout.backup_root.symlink_to(out,target_is_directory=True)
        with self.assertRaises(ValueError): self.install()
        self.assertEqual(list(out.iterdir()),[])

    def test_state_target_path_tampering_refused(self):
        self.install();state=self.load_state();state['managed']['manager']['destination']=str(self.home/'precious')
        self.save_state(state)
        with self.assertRaises(ValueError): self.call('uninstall')
        self.assertTrue(self.layout.slots()['agent:implementer'].exists())

    def test_unknown_managed_item_refused(self):
        self.install();state=self.load_state();state['managed']['evil']={}
        self.save_state(state)
        with self.assertRaises(ValueError): self.call('uninstall')

    def test_corrupt_state_refused(self):
        self.install();self.layout.state.write_text('{bad')
        with self.assertRaises(ValueError): self.call('update')

    def test_out_of_backup_restore_path_refused(self):
        self.install();state=self.load_state();state['managed']['manager']['origin']={'path':str(self.home/'outside'),'digest':'0'*64};self.save_state(state)
        with self.assertRaises(ValueError):self.call('uninstall')

    def test_missing_original_backup_refused(self):
        p=self.layout.slots()['agent:implementer'];self.put(p,'before')
        self.install(replace=True);origin=Path(self.load_state()['managed']['agent:implementer']['origin']['path']);origin.unlink()
        before=self.owned_snapshot()
        with self.assertRaises(ValueError):self.call('uninstall')
        self.assertEqual(self.owned_snapshot(),before)

    def test_changed_original_backup_refused(self):
        p=self.layout.slots()['agent:implementer'];self.put(p,'before')
        self.install(replace=True);origin=Path(self.load_state()['managed']['agent:implementer']['origin']['path']);origin.write_text('changed')
        with self.assertRaises(ValueError):self.call('uninstall')
        self.assertIn('gpt-5.6-terra',p.read_text())

    def test_installer_lock_prevents_overlapping_operations(self):
        self.put(self.layout.codex/'skillbundle.lock','pid=someone\n')
        with self.assertRaises(ValueError): self.install()
        self.assertTrue((self.layout.codex/'skillbundle.lock').exists())

    def test_failed_install_state_write_rolls_back_all_owned_bytes(self):
        before=self.owned_snapshot();real=m.apply_snapshot;failed=False
        def fail_once(path,data):
            nonlocal failed
            if path==self.layout.state and data is not None and not failed:
                failed=True;raise OSError('injected state-write failure')
            return real(path,data)
        with patch.object(m,'apply_snapshot',side_effect=fail_once):
            with self.assertRaises(OSError):self.install()
        self.assertEqual(self.owned_snapshot(),before)
        self.assertFalse((self.layout.codex/'skillbundle.lock').exists())

    def test_failed_update_rolls_back_version_and_all_files(self):
        self.install();src=self.source_copy();(src/'VERSION').write_text('4.0.1\n')
        before=self.owned_snapshot();real=m.apply_snapshot;failed=False
        def fail_once(path,data):
            nonlocal failed
            if path==self.layout.state and data is not None and not failed:
                failed=True;raise OSError('injected failure')
            return real(path,data)
        with patch.object(m,'apply_snapshot',side_effect=fail_once):
            with self.assertRaises(OSError):self.call('update',source=src)
        self.assertEqual(self.owned_snapshot(),before)

    def test_failed_uninstall_rolls_back_deleted_items(self):
        self.install();before=self.owned_snapshot();real=m.apply_snapshot;failed=False
        def fail_once(path,data):
            nonlocal failed
            if path==self.layout.slots()['agent:implementer'] and data is None and not failed:
                failed=True;raise OSError('injected deletion failure')
            return real(path,data)
        with patch.object(m,'apply_snapshot',side_effect=fail_once):
            with self.assertRaises(OSError):self.call('uninstall')
        self.assertEqual(self.owned_snapshot(),before)

    def test_backups_written_before_mutation(self):
        real=m.apply_snapshot
        def assert_prepared(path,data):
            manifests=list(self.layout.backup_root.glob('*/restore-map.json'))
            self.assertTrue(manifests)
            self.assertEqual(json.loads(manifests[-1].read_text())['status'],'PREPARED')
            return real(path,data)
        with patch.object(m,'apply_snapshot',side_effect=assert_prepared):self.install()

    def test_legacy_migration_removes_router_and_state(self):
        self.make_legacy();r=self.call('update')
        self.assertTrue(r['migrating_from_v3_1'])
        self.assertFalse(self.layout.legacy_state.exists())
        self.assertFalse((self.layout.codex/'skillbundle-v3').exists())
        self.assertIn('model = "gpt-5.6-terra"',self.layout.slots()['agent:implementer'].read_text())

    def test_legacy_original_survives_migration_and_uninstall(self):
        self.make_legacy(original=True);self.call('update')
        shutil.rmtree(self.layout.codex/'skillbundle-v3-backups')
        self.call('uninstall')
        self.assertEqual((self.layout.skills/'investigate/SKILL.md').read_text(),'Before ANY bundle\n')

    def test_legacy_failed_migration_rolls_back(self):
        self.make_legacy(original=True);before=self.owned_snapshot();old=self.layout.legacy_state.read_bytes();real=m.apply_snapshot;failed=False
        def fail_once(path,data):
            nonlocal failed
            if path==self.layout.state and not failed:
                failed=True;raise OSError('injected')
            return real(path,data)
        with patch.object(m,'apply_snapshot',side_effect=fail_once):
            with self.assertRaises(OSError): self.call('update')
        self.assertEqual(self.owned_snapshot(),before)
        self.assertEqual(self.layout.legacy_state.read_bytes(),old)

    def test_legacy_unknown_path_refused(self):
        state=self.make_legacy();state['managed'][0]['destination']=str(self.home/'unrelated');self.put(self.layout.legacy_state,json.dumps(state))
        with self.assertRaises(ValueError):self.call('update')

    def test_legacy_duplicate_label_refused(self):
        state=self.make_legacy();state['managed'].append(state['managed'][0]);self.put(self.layout.legacy_state,json.dumps(state))
        with self.assertRaises(ValueError):self.call('update')

    def test_legacy_without_state_does_not_guess(self):
        self.put(self.layout.codex/'skillbundle-v3/VERSION','3.0.0\n')
        with self.assertRaises(ValueError):self.install(replace=True)

    def test_new_role_conflict_during_migration_requires_replace(self):
        self.make_legacy();p=self.layout.slots()['agent:implementer_deep'];self.put(p,'other package')
        with self.assertRaises(ValueError):self.call('update')
        self.call('update',replace=True);self.call('uninstall')
        self.assertEqual(p.read_text(),'other package')

    def test_status_and_uninstall_from_installed_manager(self):
        self.install();script=self.layout.codex/'skillbundle/manage.py'
        env={**os.environ,'HOME':str(self.home)};env.pop('CODEX_HOME',None)
        for action in ('status','uninstall'):
            process=subprocess.run([sys.executable,str(script),action,'--user'],cwd=self.tmp.name,env=env,capture_output=True,text=True)
            self.assertEqual(process.returncode,0,process.stderr)
            self.assertIn('status',json.loads(process.stdout))
        self.assertFalse(script.exists())

    def test_unrelated_files_left_untouched(self):
        self.put(self.layout.skills/'unrelated/SKILL.md','keep')
        self.put(self.layout.codex/'agents/unrelated.toml','keep')
        self.put(self.layout.codex/'skillbundle/my-notes.txt','keep')
        self.install();self.call('uninstall')
        self.assertEqual((self.layout.skills/'unrelated/SKILL.md').read_text(),'keep')
        self.assertEqual((self.layout.codex/'agents/unrelated.toml').read_text(),'keep')
        self.assertEqual((self.layout.codex/'skillbundle/my-notes.txt').read_text(),'keep')

    def test_permission_modes_preserved_when_restoring_original(self):
        p=self.layout.slots()['agent:repo_mapper'];self.put(p,'original');p.chmod(0o600)
        self.install(replace=True);self.call('uninstall')
        self.assertEqual(p.stat().st_mode & 0o777,0o600)

    def test_empty_original_skill_subdirectory_preserved(self):
        folder=self.layout.skills/'investigate';(folder/'empty').mkdir(parents=True)
        self.put(folder/'SKILL.md','original')
        self.install(replace=True);self.call('uninstall')
        self.assertTrue((folder/'empty').is_dir())

    def test_config_warning_without_mutation(self):
        p=self.layout.codex/'config.toml';self.put(p,'[agents]\nenabled=false\n')
        original=p.read_bytes();r=self.install()
        self.assertTrue(any('agents.enabled=false' in w for w in r['warnings']))
        self.assertEqual(p.read_bytes(),original)

    def test_installed_manager_cannot_update_without_release(self):
        self.install()
        with self.assertRaises(ValueError):self.call('update',source=self.layout.codex)


if __name__=='__main__':
    unittest.main()
