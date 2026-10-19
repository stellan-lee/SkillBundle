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

    def test_autonomous_delivery_contract(self):
        delivery=(ROOT/'skills/deliver-pr/SKILL.md').read_text()
        investigation=(ROOT/'skills/investigate/SKILL.md').read_text()
        metadata=(ROOT/'skills/deliver-pr/agents/openai.yaml').read_text()
        self.assertIn('No separate `$investigate`, design approval, or shipping command is required.', delivery)
        self.assertIn('Ship the Draft PR automatically', delivery)
        self.assertIn('Escalate only genuine exceptions', delivery)
        self.assertIn('Never invoke implicitly', delivery)
        self.assertIn('allow_implicit_invocation: false', metadata)
        self.assertIn('read-only skill', investigation)
        self.assertNotIn('Bind one approved scope', delivery)
        self.assertNotIn('Missing approval |', (ROOT/'evals/cases.md').read_text())
        for role in ('implementer','code_reviewer'):
            a=(ROOT/'subagents'/f'{role}.toml').read_text()
            b=(ROOT/'subagents'/f'{role}_deep.toml').read_text()
            self.assertIn('task-authorized', a)
            self.assertEqual(tomllib.loads(a)['developer_instructions'], tomllib.loads(b)['developer_instructions'])

    def test_investigation_workflow_visualization_contract(self):
        investigation = (ROOT/'skills/investigate/SKILL.md').read_text()
        workflow = (ROOT/'skills/investigate/references/workflow.md').read_text()
        self.assertIn('[workflow.md](references/workflow.md)', investigation)
        self.assertIn('BEHAVIOR MAPPED', investigation)
        self.assertIn('do not invent an implementation plan', investigation)
        self.assertIn('flowchart TD', workflow)
        self.assertIn('5–9 nodes', workflow)
        self.assertIn('source anchors', workflow)
        self.assertIn('Do not imply `DEPLOYED` equals running', workflow)
        _, payload = m.package_payload(ROOT)
        self.assertIn('references/workflow.md', payload['skill:investigate'].files)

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
        self.assertIn('gpt-6.1-sol',p.read_text())
        saved=Path(result['backup'])/'objects/agent-implementer'
        self.assertIn('local preference',saved.read_text())

    def test_status_reports_modified_missing_and_configured_models(self):
        self.install();self.layout.slots()['agent:repo_mapper'].unlink()
        p=self.layout.slots()['agent:implementer'];self.put(p,p.read_text()+'\n# edit\n')
        rows={v['item']:v for v in self.call('status')['items']}
        self.assertEqual(rows['agent:repo_mapper']['status'],'MISSING')
        self.assertEqual(rows['agent:implementer']['status'],'MODIFIED')
        self.assertEqual(rows['agent:code_reviewer']['configured_model'],'gpt-6.1-sol')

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
        self.assertIn('gpt-6.1-sol',p.read_text())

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
        self.assertIn('model = "gpt-6.1-sol"',self.layout.slots()['agent:implementer'].read_text())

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

    def runtime_items(self):
        return {k for k in self.load_state()['managed'] if ':' in k}

    def test_selected_skill_installs_complete_directory_without_agents(self):
        self.install(skills=['investigate'])
        self.assertEqual(self.runtime_items(), {'skill:investigate'})
        self.assertFalse((self.layout.codex/'agents').exists())
        self.assertEqual(m.snapshot(self.layout.skills/'investigate'), m.snapshot(ROOT/'skills/investigate'))
        self.assertEqual(self.load_state()['installation_mode'], 'selected')

    def test_selected_agent_incremental_addition_preserves_local_skill_and_entry(self):
        self.install(skills=['investigate'])
        prior = self.load_state()['managed']['skill:investigate']
        p = self.layout.skills/'investigate/SKILL.md'
        p.write_text('local edit')
        self.install(agents=['repo_mapper'])
        self.assertEqual(self.runtime_items(), {'skill:investigate', 'agent:repo_mapper'})
        self.assertEqual(p.read_text(), 'local edit')
        self.assertEqual(self.load_state()['managed']['skill:investigate'], prior)

    def test_full_install_expands_partial_and_preserves_managed_edits(self):
        self.install(agents=['repo_mapper'])
        p = self.layout.slots()['agent:repo_mapper']
        p.write_text('local edit')
        self.install()
        self.assertEqual(len(self.runtime_items()), len(m.SKILLS) + len(m.ROLES))
        self.assertEqual(p.read_text(), 'local edit')
        self.assertEqual(self.load_state()['installation_mode'], 'full')

    def test_reinstall_selected_is_additive_even_with_new_release(self):
        self.install(skills=['investigate'])
        prior = self.load_state()['managed']['skill:investigate']
        src = self.source_copy()
        (src/'VERSION').write_text('4.4.0\n')
        (src/'skills/investigate/SKILL.md').write_text((src/'skills/investigate/SKILL.md').read_text()+'\nNew text')
        self.install(source=src, skills=['investigate'])
        self.assertEqual(self.load_state()['managed']['skill:investigate'], prior)
        row = next(r for r in self.call('status')['items'] if r['item']=='skill:investigate')
        self.assertEqual(row['version'], (ROOT/'VERSION').read_text().strip())

    def test_selected_update_preserves_other_original_and_reports_mixed_versions(self):
        p = self.layout.slots()['agent:repo_mapper']
        self.put(p, 'original')
        self.install(skills=['investigate'], agents=['repo_mapper'], replace=True)
        old = self.load_state()
        self.put(p, 'edited local agent')
        src = self.source_copy()
        (src/'VERSION').write_text('4.4.0\n')
        self.call('update', source=src, skills=['investigate'])
        new = self.load_state()
        self.assertEqual(old['managed']['agent:repo_mapper'], new['managed']['agent:repo_mapper'])
        self.assertEqual(p.read_text(), 'edited local agent')
        versions = {r['item']:r['version'] for r in self.call('status')['items']}
        self.assertEqual(versions['skill:investigate'], '4.4.0')
        self.assertEqual(versions['agent:repo_mapper'], old['version'])
        self.call('uninstall', agents=['repo_mapper'])
        self.assertEqual(p.read_text(), 'original')
        self.assertEqual(self.runtime_items(), {'skill:investigate'})

    def test_partial_update_without_selection_does_not_expand(self):
        self.install(agents=['repo_mapper'])
        self.call('update')
        self.assertEqual(self.runtime_items(), {'agent:repo_mapper'})

    def test_partial_uninstall_from_full_changes_intent(self):
        self.install()
        self.call('uninstall', skills=['investigate'])
        self.call('update')
        self.assertNotIn('skill:investigate', self.runtime_items())
        self.assertEqual(self.load_state()['installation_mode'], 'selected')

    def test_final_selected_uninstall_removes_helper_and_retains_backup(self):
        self.install(agents=['repo_mapper'])
        self.call('uninstall', agents=['repo_mapper'])
        self.assertFalse(self.layout.state.exists())
        self.assertFalse((self.layout.codex/'skillbundle/manage.py').exists())
        self.assertTrue(self.layout.backup_root.is_dir())

    def test_invalid_or_uninstalled_selection_is_refused_without_writes(self):
        before = m.snapshot(self.home)
        for action, kwargs in [('install', {'skills':['unknown']}), ('update', {'agents':['repo_mapper']}), ('uninstall', {'skills':['investigate']})]:
            with self.subTest(action=action):
                with self.assertRaises(ValueError):
                    self.call(action, dry_run=True, **kwargs)
                self.assertEqual(before, m.snapshot(self.home))
        self.install(skills=['investigate'])
        before = self.owned_snapshot()
        with self.assertRaises(ValueError):
            self.call('update', agents=['repo_mapper'])
        self.assertEqual(before, self.owned_snapshot())

    def test_selected_dry_run_and_rollback_preserve_unselected_items(self):
        self.install(agents=['repo_mapper'])
        before = self.owned_snapshot()
        self.install(skills=['investigate'], dry_run=True)
        self.assertEqual(before, self.owned_snapshot())
        real = m.apply_snapshot
        failed = False
        def fail_state(path, data):
            nonlocal failed
            if path == self.layout.state and not failed:
                failed = True
                raise OSError('injected state failure')
            return real(path, data)
        with patch.object(m, 'apply_snapshot', side_effect=fail_state):
            with self.assertRaises(OSError):
                self.install(skills=['investigate'])
        self.assertEqual(before, self.owned_snapshot())

    def test_selective_legacy_migration_requires_full_operation(self):
        self.make_legacy()
        before = self.owned_snapshot()
        with self.assertRaisesRegex(ValueError, 'full bundle migration'):
            self.call('update', skills=['investigate'])
        self.assertEqual(before, self.owned_snapshot())
        self.call('update')
        self.assertEqual(self.load_state()['installation_mode'], 'full')

    def test_old_state_defaults_to_full_and_preserves_item_versions_on_partial_update(self):
        self.install()
        old = self.load_state()
        old.pop('installation_mode')
        old.pop('item_versions')
        self.save_state(old)
        src = self.source_copy()
        (src/'VERSION').write_text('4.4.0\n')
        self.call('update', source=src, agents=['repo_mapper'])
        new = self.load_state()
        self.assertEqual(new['installation_mode'], 'full')
        self.assertEqual(new['managed']['skill:investigate'], old['managed']['skill:investigate'])
        self.assertEqual(new['item_versions']['skill:investigate'], old['version'])

    def test_selective_operations_preserve_retired_device_ownership(self):
        self.install(skills=['investigate'])
        p = self.layout.slots()['skill:create-deviceshifu']
        self.put(p/'SKILL.md', 'old device skill')
        old = self.load_state()
        old['managed']['skill:create-deviceshifu'] = {'destination':str(p), 'digest':m.snapshot(p).digest(), 'origin':None}
        self.save_state(old)
        self.call('update', skills=['investigate'])
        self.assertEqual(self.load_state()['managed']['skill:create-deviceshifu'], old['managed']['skill:create-deviceshifu'])
        self.assertEqual((p/'SKILL.md').read_text(), 'old device skill')
        # An implicit collection update also retires old partial ownership.
        self.call('update')
        self.assertFalse(p.exists())

    def test_installed_helper_selective_uninstall_needs_no_release(self):
        self.install(skills=['investigate'], agents=['repo_mapper'])
        script = self.layout.codex/'skillbundle/manage.py'
        result = subprocess.run([sys.executable, str(script), 'uninstall', '--user', '--agent', 'repo_mapper'], env={**os.environ,'HOME':str(self.home),'CODEX_HOME':str(self.layout.codex)}, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.runtime_items(), {'skill:investigate'})


    def test_selective_conflict_and_symlink_guards(self):
        target = self.layout.slots()['agent:repo_mapper']
        self.put(target, 'unowned')
        with self.assertRaises(ValueError):
            self.install(agents=['repo_mapper'])
        self.assertEqual(target.read_text(), 'unowned')
        target.unlink()
        original = self.home/'original'
        original.write_text('preserve')
        target.symlink_to(original)
        with self.assertRaises(ValueError):
            self.install(agents=['repo_mapper'], replace=True)
        self.assertEqual(original.read_text(), 'preserve')
        self.assertFalse(self.layout.state.exists())

    def test_selective_project_and_custom_codex_scopes(self):
        repo = self.home/'project with spaces'
        repo.mkdir()
        self.install(repo=repo, agents=['repo_mapper'])
        project_layout = m.layout_for(self.home, repo=repo)
        self.assertTrue(project_layout.slots()['agent:repo_mapper'].exists())
        self.assertFalse(project_layout.skills.exists())
        self.call('uninstall', repo=repo, agents=['repo_mapper'])
        custom = self.home/'custom codex'
        self.install(codex_home=custom, skills=['investigate'])
        self.assertTrue((custom/'skillbundle/state.json').exists())
        self.assertTrue((self.home/'.agents/skills/investigate').exists())
        self.assertFalse((self.home/'.codex').exists())
        self.call('uninstall', codex_home=custom, skills=['investigate'])

    def test_partial_uninstall_preserves_other_entry_and_backups_exactly(self):
        target = self.layout.slots()['agent:repo_mapper']
        self.put(target, 'original')
        self.install(skills=['investigate'], agents=['repo_mapper'], replace=True)
        old = self.load_state()['managed']['agent:repo_mapper']
        backup = Path(old['origin']['path'])
        original = m.snapshot(backup)
        target.write_text('user edited')
        self.call('uninstall', skills=['investigate'])
        self.assertEqual(old, self.load_state()['managed']['agent:repo_mapper'])
        self.assertEqual(m.snapshot(backup), original)
        self.assertEqual(target.read_text(), 'user edited')


    def test_legacy_full_to_partial_update_releases_standalone_ownership(self):
        self.install()
        device = self.layout.slots()['skill:create-deviceshifu']
        self.put(device/'SKILL.md', 'old bundled device skill')
        old = self.load_state()
        old['version'] = '4.1.0'
        old.pop('installation_mode')
        old.pop('item_versions')
        old['managed']['skill:create-deviceshifu'] = {
            'destination': str(device), 'digest': m.snapshot(device).digest(), 'origin': None}
        self.save_state(old)
        self.call('uninstall', agents=['repo_mapper'])
        self.assertEqual(self.load_state()['installation_mode'], 'selected')
        self.assertTrue(device.exists())
        standalone = ROOT.parent/'create-deviceshifu/scripts/manage.py'
        command = [sys.executable, str(standalone), 'install', '--user']
        env = {**os.environ, 'HOME': str(self.home), 'CODEX_HOME': str(self.layout.codex)}
        blocked = subprocess.run(command, env=env, capture_output=True, text=True)
        self.assertNotEqual(blocked.returncode, 0)
        self.call('update')
        self.assertFalse(device.exists())
        self.assertNotIn('skill:create-deviceshifu', self.runtime_items())
        self.assertNotIn('agent:repo_mapper', self.runtime_items())
        self.assertFalse(self.layout.slots()['agent:repo_mapper'].exists())
        self.assertEqual(self.load_state()['installation_mode'], 'selected')
        installed = subprocess.run(command, env=env, capture_output=True, text=True)
        self.assertEqual(installed.returncode, 0, installed.stderr)
        self.assertTrue((device/'SKILL.md').exists())


    def leave_only_retired_device_owned(self, replace=False):
        self.install(replace=replace)
        device = self.layout.slots()['skill:create-deviceshifu']
        self.put(device/'SKILL.md', 'old bundled device skill')
        old = self.load_state()
        old['version'] = '4.1.0'
        old.pop('installation_mode')
        old.pop('item_versions')
        old['managed']['skill:create-deviceshifu'] = {
            'destination': str(device), 'digest': m.snapshot(device).digest(), 'origin': None}
        self.save_state(old)
        self.call('uninstall', skills=m.SKILLS, agents=m.ROLES)
        self.assertEqual(set(self.load_state()['managed']),
                         {'skill:create-deviceshifu', 'manager', 'version'})
        self.assertEqual(self.load_state()['installation_mode'], 'selected')
        return device

    def test_implicit_retirement_of_final_item_cleans_management_state(self):
        device = self.leave_only_retired_device_owned()
        self.call('update')
        self.assertFalse(device.exists())
        self.assertFalse(self.layout.state.exists())
        self.assertFalse((self.layout.codex/'skillbundle').exists())
        self.assertTrue(self.layout.backup_root.is_dir())
        self.assertEqual(self.call('status')['status'], 'NOT_INSTALLED')

    def test_final_implicit_retirement_restores_original_management_files(self):
        slots = self.layout.slots()
        self.put(slots['manager'], 'original manager')
        self.put(slots['version'], 'original version')
        device = self.leave_only_retired_device_owned(replace=True)
        self.call('update')
        self.assertFalse(device.exists())
        self.assertFalse(self.layout.state.exists())
        self.assertEqual(slots['manager'].read_text(), 'original manager')
        self.assertEqual(slots['version'].read_text(), 'original version')
        self.assertTrue(self.layout.backup_root.is_dir())
        self.assertEqual(self.call('status')['status'], 'NOT_INSTALLED')


if __name__=='__main__':
    unittest.main()
