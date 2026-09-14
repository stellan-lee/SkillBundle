#!/usr/bin/env python3
"""Patch an exact text run in one slide, preserving all other ZIP member bytes.
Refuses cross-run matches and ambiguity. Always writes a different file.
"""
from __future__ import annotations
import argparse
from pathlib import Path
import sys
from zipfile import ZipFile
from common import sha256, write_json
from inspect_pptx import get_inventory, NS


def patch(src, dst, slide_id, old, new, shape_id=None, all_matches=False):
    from lxml import etree
    src,dst=Path(src).resolve(),Path(dst).resolve()
    if src==dst:
        raise ValueError('Refusing to overwrite the original deck.')
    if dst.exists():
        raise ValueError(f'Output already exists: {dst}')
    inv=get_inventory(src)
    matches=[s for s in inv['slides'] if s['native_slide_id']==str(slide_id) or s['id']==str(slide_id)]
    if len(matches)!=1:
        raise ValueError('Slide ID must be obtained from inspect_pptx.py.')
    part=matches[0]['part']
    with ZipFile(src) as zin:
        raw=zin.read(part)
        parser=etree.XMLParser(resolve_entities=False,no_network=True)
        tree=etree.fromstring(raw,parser=parser)
        nodes=[]
        for text in tree.findall('.//a:t',NS):
            if text.text!=old:
                continue
            if shape_id is not None:
                owner=text.getparent()
                actual=None
                while owner is not None:
                    if etree.QName(owner).localname in ('sp','graphicFrame','pic'):
                        prop=owner.find('.//p:cNvPr',NS)
                        if prop is not None:
                            actual=prop.get('id')
                        break
                    owner=owner.getparent()
                if actual!=str(shape_id):
                    continue
            nodes.append(text)
        if not nodes:
            raise ValueError('No exact text-run match; cross-run text needs a richer edit, not style flattening.')
        if len(nodes)>1 and not all_matches:
            raise ValueError(f'{len(nodes)} matches; provide shape ID or explicitly use --all-matches.')
        for n in nodes:
            n.text=new
        edited=etree.tostring(tree,encoding='UTF-8',xml_declaration=True,standalone=True)
        dst.parent.mkdir(parents=True,exist_ok=True)
        temporary=dst.with_name('.'+dst.name+'.tmp')
        if temporary.exists():
            raise ValueError(f'Temporary output exists: {temporary}')
        try:
            with ZipFile(temporary,'w') as zout:
                for info in zin.infolist():
                    zout.writestr(info,edited if info.filename==part else zin.read(info.filename))
            temporary.replace(dst)
        finally:
            temporary.unlink(missing_ok=True)
    return {'source_sha256':sha256(src),'artifact_sha256':sha256(dst),'changed_part':part,
            'replacements':len(nodes),'slide_id':matches[0]['id'],
            'note':'Exact XML edit only; render and review before delivery.'}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('input');p.add_argument('output');p.add_argument('--slide-id',required=True)
    p.add_argument('--shape-id');p.add_argument('--old',required=True);p.add_argument('--new',required=True)
    p.add_argument('--all-matches',action='store_true');p.add_argument('--report')
    a=p.parse_args()
    r=patch(a.input,a.output,a.slide_id,a.old,a.new,a.shape_id,a.all_matches)
    if a.report:write_json(a.report,r)
    print(f"Patched {r['replacements']} run(s) in {r['slide_id']}; original unchanged.")


if __name__=='__main__':
    try:main()
    except Exception as e:
        print(f'ERROR: {e}',file=sys.stderr);raise SystemExit(2)
