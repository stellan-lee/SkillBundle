"""Regression checks for local helpers, not a real model or independent review evaluation.
Run: python3 -m unittest discover -s tests -v
"""
from __future__ import annotations
import copy, hashlib, importlib.util, json, os, re, subprocess, sys, tempfile, tomllib, unittest
from pathlib import Path
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[1]; SKILL=ROOT/'skills/deck';TOOLS=SKILL/'scripts'
sys.path.insert(0,str(TOOLS))
from cash_model import compute
from common import read_json,write_json,sha256
from inspect_pptx import get_inventory
from patch_text import patch
from compare_renders import compare
from check_job import gate,validate

class BundleTests(unittest.TestCase):
 def test_agents_native_config(self):
  agents=list((ROOT/'agents').glob('*.toml'));self.assertEqual(len(agents),4)
  for path in agents:
   value=tomllib.loads(path.read_text());self.assertEqual(value['name'],path.stem)
   self.assertTrue(value['description']);self.assertTrue(value['developer_instructions'])
   self.assertNotIn('model',value)
  self.assertEqual(tomllib.loads((ROOT/'agents/deck_visual_reviewer.toml').read_text())['sandbox_mode'],'read-only')
 def test_skill_index_references_exist(self):
  text=(SKILL/'SKILL.md').read_text()
  for path in re.findall(r'`((?:references|profiles|components|scripts)/[^`]+)`',text):
   self.assertTrue((SKILL/path).exists(),path)
 def test_reference_provenance(self):
  root=SKILL/'assets/reference';p=read_json(root/'PROVENANCE.json');self.assertEqual(len(p['images']),4)
  for image in p['images']:self.assertEqual(sha256(root/image['path']),image['sha256'])
 def test_no_font_or_dependency_binaries(self):
  for p in ROOT.rglob('*'):
   if p.is_file():self.assertNotIn(p.suffix.lower(),{'.ttf','.otf','.woff','.woff2','.exe','.dmg'})
   self.assertNotIn('node_modules',p.parts)
 def test_templates_validate(self):
  for name in ['brief','slides','review']:validate(read_json(SKILL/f'templates/{name}.example.json'),f'{name}.schema.json')

class InstallTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
  self.project=self.root/'project';self.project.mkdir()
  (self.project/'.codex').mkdir();(self.project/'.codex/config.toml').write_text('model = "user-model"\n')
  (self.project/'AGENTS.md').write_text('user-owned instructions\n')
 def cmd(self,command,*extra,success=True):
  p=subprocess.run([sys.executable,str(ROOT/'scripts/manage.py'),command,'--project',str(self.project),*extra],capture_output=True,text=True)
  self.assertEqual(p.returncode,0 if success else 2,p.stdout+p.stderr);return p
 def test_dry_run_no_mutation(self):
  self.cmd('install','--dry-run');self.assertFalse((self.project/'.agents').exists());self.assertFalse((self.project/'.codex/deck-bundle').exists())
 def test_install_preserves_config_and_instructions(self):
  before={p:sha256(p) for p in [self.project/'.codex/config.toml',self.project/'AGENTS.md']}
  self.cmd('install')
  self.assertTrue((self.project/'.agents/skills/deck/SKILL.md').exists())
  self.assertTrue((self.project/'.codex/agents/deck_visual_reviewer.toml').exists())
  self.assertEqual({p:sha256(p) for p in before},before)
  self.cmd('status');self.cmd('update')
 def test_existing_unowned_skill_rejected(self):
  dest=self.project/'.agents/skills/deck';dest.mkdir(parents=True);(dest/'owned.txt').write_text('leave')
  self.cmd('install',success=False);self.assertEqual((dest/'owned.txt').read_text(),'leave')
 def test_existing_unowned_agent_rejected(self):
  dest=self.project/'.codex/agents';dest.mkdir();(dest/'deck_visual_reviewer.toml').write_text('existing')
  self.cmd('install',success=False);self.assertFalse((self.project/'.agents').exists())
 def test_local_edit_refused_then_backed_up(self):
  self.cmd('install');f=self.project/'.agents/skills/deck/SKILL.md';f.write_text('LOCAL CHANGE')
  self.cmd('update',success=False);self.assertEqual(f.read_text(),'LOCAL CHANGE')
  self.cmd('update','--backup-modified')
  backups=list((self.project/'.codex/deck-bundle/backups').glob('*/skills/deck/SKILL.md'))
  self.assertTrue(any(p.read_text()=='LOCAL CHANGE' for p in backups));self.assertIn('name: deck',f.read_text())
 def test_uninstall_preserves_unmanaged(self):
  self.cmd('install');f=self.project/'.agents/skills/deck/extra-local.txt';f.write_text('keep')
  other=self.project/'.codex/agents/unrelated.toml';other.write_text('keep')
  self.cmd('uninstall');self.assertEqual(f.read_text(),'keep');self.assertEqual(other.read_text(),'keep')
  self.assertFalse((self.project/'.agents/skills/deck/SKILL.md').exists())
  self.assertTrue((self.project/'.codex/config.toml').exists())
 def test_missing_state_not_guessed(self):self.cmd('uninstall',success=False)
 def test_default_model_policy_is_explicit(self):
  self.cmd('install');value=tomllib.loads((self.project/'.codex/agents/deck_visual_reviewer.toml').read_text())
  self.assertEqual(value['model'],'gpt-6.1-sol');self.assertEqual(value['model_reasoning_effort'],'high')
 def test_partial_model_override_keeps_default_model_and_accepts_max(self):
  policy=self.root/'models-max.json';write_json(policy,{'deck_visual_reviewer':{'model_reasoning_effort':'max'}})
  self.cmd('install','--model-policy',str(policy));value=tomllib.loads((self.project/'.codex/agents/deck_visual_reviewer.toml').read_text())
  self.assertEqual(value['model'],'gpt-6.1-sol');self.assertEqual(value['model_reasoning_effort'],'max')
 def test_default_model_rejects_unsupported_minimal_effort(self):
  policy=self.root/'models-minimal.json';write_json(policy,{'deck_visual_reviewer':{'model_reasoning_effort':'minimal'}})
  self.cmd('install','--model-policy',str(policy),success=False)
  self.assertFalse((self.project/'.codex/agents/deck_visual_reviewer.toml').exists())
 def test_custom_model_policy_persists(self):
  policy=self.root/'models.json';write_json(policy,{'deck_visual_reviewer':{'model':'account-model','model_reasoning_effort':'high'}})
  self.cmd('install','--model-policy',str(policy));self.cmd('update')
  value=tomllib.loads((self.project/'.codex/agents/deck_visual_reviewer.toml').read_text());self.assertEqual(value['model'],'account-model')
 def test_symlink_target_rejected(self):
  real=self.root/'other';real.mkdir();dest=self.project/'.agents';dest.mkdir();(dest/'skills').symlink_to(real,target_is_directory=True)
  self.cmd('install',success=False);self.assertEqual(list(real.iterdir()),[])
 def test_user_scope_custom_codex_home(self):
  home=self.root/'home';home.mkdir();codex=self.root/'custom'
  env={**os.environ,'HOME':str(home),'CODEX_HOME':str(codex)}
  p=subprocess.run([sys.executable,str(ROOT/'scripts/manage.py'),'install','--user'],capture_output=True,text=True,env=env)
  self.assertEqual(p.returncode,0,p.stderr)
  self.assertTrue((home/'.agents/skills/deck/SKILL.md').exists());self.assertTrue((codex/'agents/deck_data_modeler.toml').exists())
  self.assertFalse((home/'.codex').exists())
 def test_state_path_traversal_rejected(self):
  self.cmd('install');p=self.project/'.codex/deck-bundle/state.json';v=read_json(p);v['files']['skills/../../outside']={'sha256':'0'*64};write_json(p,v)
  self.cmd('uninstall',success=False)

class CashTests(unittest.TestCase):
 def fixture(self):return read_json(SKILL/'examples/cash-input.example.json')
 def test_same_ledger_identity_and_recovery(self):
  r=compute(self.fixture());s=r['summary'];self.assertEqual(s['net'],'60.00');self.assertEqual(s['cash_roi_percent'],'14.29');self.assertEqual(s['first_recovery_month'],10)
  for row in r['rows']:
   from decimal import Decimal as D
   self.assertEqual(D(row['cumulative_current'])-D(row['cumulative_proposed']),D(row['cumulative_net']))
 def test_no_recovery(self):
  f=self.fixture()
  for row in f['rows'][1:]:row['added']='60.00'
  self.assertIsNone(compute(f)['summary']['first_recovery_month'])
 def test_zero_denominator(self):
  f=self.fixture()
  for row in f['rows']:row['added']='0.00'
  self.assertIsNone(compute(f)['summary']['cash_roi_percent'])
 def test_recovery_can_reverse(self):
  f=self.fixture();f['rows'][11]['added']='1000.00';r=compute(f)['summary'];self.assertEqual(r['first_recovery_month'],10);self.assertIsNone(r['sustained_recovery_month'])
 def test_missing_nonfinite_negative_and_precision_rejected(self):
  for value in [None,True,'NaN','-1','0.001']:
   with self.subTest(value=value):
    f=self.fixture();f['rows'][1]['current']=value
    with self.assertRaises(ValueError):compute(f)
 def test_months_must_be_explicit_integers(self):
  for value in [True,1.0,2]:
   f=self.fixture();f['rows'][1]['month']=value
   with self.assertRaises(ValueError):compute(f)
 def test_illustrative_does_not_generate_numbers(self):
  f=self.fixture();f['mode']='illustrative'
  with self.assertRaises(ValueError):compute(f)
 def test_verified_needs_source_refs(self):
  f=self.fixture();f['mode']='verified'
  with self.assertRaises(ValueError):compute(f)

class PptxTests(unittest.TestCase):
 def setUp(self):
  from pptx import Presentation
  from pptx.util import Inches
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name);self.src=self.root/'original.pptx'
  p=Presentation()
  for index in range(2):
   s=p.slides.add_slide(p.slide_layouts[6]);s.shapes.add_textbox(Inches(1), Inches(1), Inches(4), Inches(1)).text=f'Title {index+1}'
  p.save(self.src)
 def test_inventory_stable_ids(self):
  inv=get_inventory(self.src);self.assertEqual(inv['slide_count'],2);self.assertEqual(inv['slides'][0]['native_slide_id'],'256')
 def test_patch_preserves_unrelated_zip_parts(self):
  before=sha256(self.src);out=self.root/'edited.pptx';r=patch(self.src,out,'256','Title 1','New title')
  self.assertEqual(sha256(self.src),before)
  with ZipFile(self.src) as a,ZipFile(out) as b:
   for part in a.namelist():
    if part!=r['changed_part']:self.assertEqual(a.read(part),b.read(part),part)
  self.assertIn('New title',str(get_inventory(out)))
 def test_refuse_original_and_existing_output(self):
  with self.assertRaises(ValueError):patch(self.src,self.src,'256','Title 1','x')
  dst=self.root/'exists.pptx';dst.write_bytes(b'preserve')
  with self.assertRaises(ValueError):patch(self.src,dst,'256','Title 1','x')
  self.assertEqual(dst.read_bytes(),b'preserve')
 def test_refuse_ambiguous_and_crossrun(self):
  from pptx import Presentation
  from pptx.util import Inches
  p=Presentation(self.src);p.slides[0].shapes.add_textbox(Inches(1), Inches(2), Inches(4), Inches(1)).text='Title 1';p.save(self.src)
  with self.assertRaises(ValueError):patch(self.src,self.root/'out.pptx','256','Title 1','x')
  with self.assertRaises(ValueError):patch(self.src,self.root/'out.pptx','256','Title','x')

class RenderDiffTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
 def fixture(self,name,colors):
  from PIL import Image
  d=self.root/name;d.mkdir();pages=[]
  for i,color in enumerate(colors,1):
   p=d/f'{i}.png';Image.new('RGB',(12,8),color).save(p);pages.append({'physical_index':i,'path':p.name,'sha256':sha256(p)})
  write_json(d/'render.json',{'renderer':{'test':'same'},'page_count':len(pages),'pages':pages});return d/'render.json'
 def test_unexpected_changed_page_detected(self):
  a=self.fixture('a',['white','white']);b=self.fixture('b',['white','black'])
  self.assertEqual(compare(a,b)['status'],'fail');self.assertEqual(compare(a,b,{2})['status'],'pass')
 def test_mapping_required_for_count_change(self):
  a=self.fixture('a',['white']);b=self.fixture('b',['white','black'])
  with self.assertRaises(ValueError):compare(a,b)
  m=[{'before':1,'after':1,'allowed':False},{'before':None,'after':2,'allowed':True}]
  self.assertEqual(compare(a,b,mapping=m)['status'],'pass')
 def test_mismatched_environment_rejected(self):
  a=self.fixture('a',['white']);b=self.fixture('b',['white']);data=read_json(b);data['renderer']['test']='different';write_json(b,data)
  with self.assertRaises(ValueError):compare(a,b)

class GateTests(unittest.TestCase):
 """Gate record fixtures are synthetic unit tests, not independent model reviews."""
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.job=Path(self.tmp.name)
  b=read_json(SKILL/'templates/brief.example.json');b.update(purpose='test',audience='test',decision='test');b['review_policy']['allow_self_review']=True;write_json(self.job/'brief.json',b)
  write_json(self.job/'slides.json',{'slides':[{'id':'test.one','physical_index':1,'title':'test','takeaway':'test','visual_type':'test'}]})
  (self.job/'out').mkdir();(self.job/'out/deck.pptx').write_bytes(b'unit-test-artifact-not-pptx')
  for name in ['1.png','deck.pdf','montage.jpg']:(self.job/'out'/name).write_bytes(b'unit-test-'+name.encode())
  m={'artifact_sha256':sha256(self.job/'out/deck.pptx'),'page_count':1,'pages':[{'physical_index':1,'path':'1.png','sha256':sha256(self.job/'out/1.png')}],
     'pdf':'deck.pdf','pdf_sha256':sha256(self.job/'out/deck.pdf'),'montage':'montage.jpg','montage_sha256':sha256(self.job/'out/montage.jpg')}
  write_json(self.job/'out/render.json',m)
  r=read_json(SKILL/'templates/review.example.json');r.update(brief_sha256=sha256(self.job/'brief.json'),artifact_sha256=m['artifact_sha256'],render_manifest_sha256=sha256(self.job/'out/render.json'),reviewer='UNIT TEST ONLY',review_kind='self',verdict='pass',reviewed_pages=[1],whole_montage_reviewed=True)
  for check in r['checks']:check['status']='pass';check['evidence']='Synthetic gate unit test only; no visual inspection claimed.'
  write_json(self.job/'review.json',r)
  d=read_json(SKILL/'templates/delivery.example.json');d.update(artifact='out/deck.pptx',render_manifest='out/render.json',files={'pptx':'out/deck.pptx','pdf':'out/deck.pdf','montage':'out/montage.jpg'})
  write_json(self.job/'delivery.json',d)
 def test_consistent_records(self):self.assertEqual(gate(self.job)['status'],'ready')
 def test_final_bytes_staleness(self):
  (self.job/'out/deck.pptx').write_bytes(b'changed');self.assertEqual(gate(self.job)['status'],'draft')
 def test_unauthorized_self_review(self):
  b=read_json(self.job/'brief.json');b['review_policy']['allow_self_review']=False;write_json(self.job/'brief.json',b);self.assertEqual(gate(self.job)['status'],'draft')
 def test_independent_needs_invocation(self):
  r=read_json(self.job/'review.json');r['review_kind']='independent';write_json(self.job/'review.json',r);self.assertEqual(gate(self.job)['status'],'draft')
 def test_numeric_scope_cannot_silently_become_diagram(self):
  b=read_json(self.job/'brief.json');b['data_policy']['financial_mode']='scenario';write_json(self.job/'brief.json',b);self.assertEqual(gate(self.job)['status'],'draft')
 def test_unresolved_major_blocks(self):
  r=read_json(self.job/'review.json');r['issues']=[{'id':'test','severity':'major','status':'open','slide_id':'test.one','observation':'test','repair':'test'}];write_json(self.job/'review.json',r);self.assertEqual(gate(self.job)['status'],'draft')
 def test_revision_needs_regression(self):
  b=read_json(self.job/'brief.json');b['mode']='revise';write_json(self.job/'brief.json',b);self.assertEqual(gate(self.job)['status'],'draft')
 def test_changed_render_blocks(self):
  (self.job/'out/1.png').write_bytes(b'changed');self.assertEqual(gate(self.job)['status'],'draft')

if __name__=='__main__':unittest.main()
