#!/usr/bin/env python3
"""Compare two same-environment page-render sets. Detects changes, not visual quality."""
from __future__ import annotations
import argparse
from pathlib import Path
import sys
from common import read_json,write_json,sha256,inside


def compare(before_path,after_path,allowed=None,mapping=None,tolerance=0.0):
    from PIL import Image,ImageChops,ImageStat
    before_path,after_path=Path(before_path).resolve(),Path(after_path).resolve()
    b,a=read_json(before_path),read_json(after_path)
    if b['renderer']!=a['renderer']:
        raise ValueError('Renderer/options differ; rerender both before judging regression.')
    if mapping is None:
        if b['page_count']!=a['page_count']:
            raise ValueError('Slide count changed; supply a complete --map JSON.')
        mapping=[{'before':i,'after':i,'allowed':i in (allowed or set())} for i in range(1,a['page_count']+1)]
    seen_b=[];seen_a=[]
    for m in mapping:
        if m.get('before') is not None:seen_b.append(m['before'])
        if m.get('after') is not None:seen_a.append(m['after'])
    if sorted(seen_b)!=list(range(1,b['page_count']+1)) or sorted(seen_a)!=list(range(1,a['page_count']+1)):
        raise ValueError('Mapping must cover each old/new page exactly once, with null for insertions/deletions.')
    results=[]
    for m in mapping:
        bi,ai=m.get('before'),m.get('after'); permitted=bool(m.get('allowed',False))
        if bi is None or ai is None:
            results.append({'before':bi,'after':ai,'changed':True,'allowed':permitted,'kind':'insert' if bi is None else 'delete'})
            continue
        bp,ap=b['pages'][bi-1],a['pages'][ai-1]
        bimg,aimg=inside(before_path.parent,bp['path']),inside(after_path.parent,ap['path'])
        if sha256(bimg)!=bp['sha256'] or sha256(aimg)!=ap['sha256']:
            raise ValueError('Render files changed after manifest creation.')
        with Image.open(bimg) as x,Image.open(aimg) as y:
            if x.size!=y.size:
                raise ValueError('Page pixel dimensions differ; comparison would be misleading.')
            delta=ImageChops.difference(x.convert('RGB'),y.convert('RGB'))
            mean=sum(ImageStat.Stat(delta).mean)/(3*255)
            changed=mean>tolerance
        results.append({'before':bi,'after':ai,'changed':changed,'allowed':permitted,'normalized_mean_difference':mean})
    unexpected=[r for r in results if r['changed'] and not r['allowed']]
    return {'status':'fail' if unexpected else 'pass','results':results,'unexpected_changes':len(unexpected),
            'before_manifest_sha256':sha256(before_path),'after_manifest_sha256':sha256(after_path),
            'note':'A pixel difference is not a quality verdict; inspect changed images.'}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('before');p.add_argument('after');p.add_argument('--allowed-pages',default='');p.add_argument('--map');p.add_argument('--out',required=True);p.add_argument('--tolerance',type=float,default=0.0)
    a=p.parse_args()
    if not 0<=a.tolerance<=1:raise ValueError('Tolerance must be 0..1.')
    allowed={int(x) for x in a.allowed_pages.split(',') if x.strip()}
    result=compare(a.before,a.after,allowed,read_json(a.map) if a.map else None,a.tolerance)
    write_json(a.out,result);print(result['status']);return 2 if result['unexpected_changes'] else 0


if __name__=='__main__':
    try:raise SystemExit(main())
    except Exception as e:
        print(f'ERROR: {e}',file=sys.stderr);raise SystemExit(2)
