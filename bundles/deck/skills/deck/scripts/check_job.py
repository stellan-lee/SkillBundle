#!/usr/bin/env python3
"""Validate job records and bind review to final bytes. Does not judge images or source truth."""
from __future__ import annotations
import argparse
from pathlib import Path
import sys
from common import read_json,write_json,sha256,skill_root,inside


def validate(value,schema_name):
    import jsonschema
    jsonschema.Draft202012Validator(read_json(skill_root()/'schemas'/schema_name)).validate(value)


def gate(job):
    job=Path(job).resolve();problems=[]
    def error(message):problems.append(message)
    try:
        brief=read_json(job/'brief.json');validate(brief,'brief.schema.json')
        if '__NEEDS_INPUT__' in str(brief):error('Brief still contains unresolved template markers.')
        if brief.get('unresolved_business_questions'):error('Brief has unresolved blocking business questions.')
        slides=read_json(job/'slides.json');validate(slides,'slides.schema.json')
        ids=[s['id'] for s in slides['slides']]
        if len(set(ids))!=len(ids):error('Duplicate stable slide IDs.')
        delivery=read_json(job/'delivery.json')
        artifact=inside(job,delivery['artifact']);manifest_path=inside(job,delivery['render_manifest']);review_path=inside(job,delivery['review_report'])
        artifact_hash=sha256(artifact);render=read_json(manifest_path);review=read_json(review_path);validate(review,'review.schema.json')
        if artifact_hash!=render['artifact_sha256']:error('Rendered artifact does not match final PPTX/PDF bytes.')
        if artifact_hash!=review['artifact_sha256']:error('Review targets an older/different artifact.')
        if sha256(manifest_path)!=review['render_manifest_sha256']:error('Review targets an older/different render manifest.')
        if review['brief_sha256']!=sha256(job/'brief.json'):error('Review targets a changed or older brief.')
        if review['criteria_version']!=brief['criteria_version']:error('Review used a different acceptance-criteria version.')
        count=render['page_count']
        if [s['physical_index'] for s in slides['slides']]!=list(range(1,count+1)):error('Slide plan does not cover rendered pages in physical order.')
        if len(render['pages'])!=count: error('Render manifest page count mismatch.')
        for page in render['pages']:
            path=inside(manifest_path.parent,page['path'])
            if sha256(path)!=page['sha256']:error(f"Rendered page changed: {page['physical_index']}")
        for path_key,hash_key in [('pdf','pdf_sha256'),('montage','montage_sha256')]:
            if sha256(inside(manifest_path.parent,render[path_key]))!=render[hash_key]:error(f'{path_key} evidence changed.')
        if not review['whole_montage_reviewed']:error('Whole-deck montage was not reviewed.')
        expected=set(range(1,count+1))
        if brief['mode']=='revise' and (job/'change.json').exists():
            change=read_json(job/'change.json')
            expected=set(change['allowed_physical_pages'])
            if not expected or not expected <= set(range(1,count+1)):error('Invalid changed-page coverage.')
        if not expected<=set(review['reviewed_pages']):error('Not all required pages were reviewed full-size.')
        if review['review_kind']=='independent':
            if not review.get('invocation_id'):error('Independent review lacks actual invocation/thread ID.')
        elif not brief['review_policy']['allow_self_review']:
            error('Self-review is not authorized as the only review for this job.')
        if review['verdict']!='pass':error('Reviewer verdict is not pass.')
        for issue in review['issues']:
            if issue['severity'] in ('blocker','major') and issue['status']!='fixed':error(f"Unresolved {issue['severity']}: {issue['id']}")
        checks={c['id']:c for c in review['checks']}
        for key in ('scope','visual'):
            if checks.get(key,{}).get('status')!='pass':error(f'Required {key} check did not pass.')
        fmode=brief['data_policy']['financial_mode']
        if fmode in ('scenario','verified'):
            from cash_model import compute
            if not delivery.get('cash_input') or not delivery.get('cash_output'):
                error('Quantified cash business case lacks model input/output. Do not silently substitute an illustrative diagram.')
            else:
                inp=read_json(inside(job,delivery['cash_input']));out=read_json(inside(job,delivery['cash_output']))
                if inp.get('mode')!=fmode:error('Cash input mode differs from frozen brief.')
                if compute(inp)!=out:error('Cash result is stale or manually changed.')
                if checks.get('data',{}).get('status')!='pass':error('Quantified data/source audit did not pass.')
        if brief['mode']=='revise':
            diff_path=delivery.get('regression_report')
            if not diff_path:error('Revision has no regression report.')
            else:
                diff=read_json(inside(job,diff_path))
                if diff.get('status')!='pass' or diff.get('after_manifest_sha256')!=sha256(manifest_path):error('Regression report failed or is stale.')
        for kind in brief['deliverables']:
            target=delivery.get('files',{}).get(kind)
            if not target or not inside(job,target).exists():error(f'Requested deliverable missing: {kind}')
        if not delivery.get('editability'):error('Editability not stated.')
    except (KeyError,ValueError,OSError) as exc:
        error(str(exc))
    except Exception as exc:
        error(f'{type(exc).__name__}: {exc}')
    return {'status':'draft' if problems else 'ready','errors':problems,
            'note':'Checks establish record/hash consistency, not source truth, semantic image quality, actual independent review, or PowerPoint renderer parity.'}


def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='cmd',required=True)
    g=sub.add_parser('gate');g.add_argument('--job',required=True);g.add_argument('--out')
    v=sub.add_parser('validate');v.add_argument('file');v.add_argument('--schema',required=True,choices=['brief','slides','review'])
    a=p.parse_args()
    if a.cmd=='validate':validate(read_json(a.file),a.schema+'.schema.json');print('schema valid');return 0
    r=gate(a.job)
    if a.out:write_json(a.out,r)
    print(r['status'])
    for e in r['errors']:print('- '+e)
    return 0 if r['status']=='ready' else 2


if __name__=='__main__':
    try:raise SystemExit(main())
    except Exception as e:
        print(f'ERROR: {e}',file=sys.stderr);raise SystemExit(2)
