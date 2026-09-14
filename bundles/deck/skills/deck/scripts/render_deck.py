#!/usr/bin/env python3
"""Render a local PPTX/PDF to PNGs, montage and a hash-bound manifest.
Uses a new output directory and an isolated LibreOffice user profile. No uploads.
"""
from __future__ import annotations
import argparse
import importlib.metadata
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from common import sha256, write_json
from doctor import office_executable


def render(source, output, dpi=120):
    import fitz
    from PIL import Image, ImageDraw
    source=Path(source).resolve(strict=True); output=Path(output).resolve()
    if source.suffix.lower() not in ('.pptx','.pdf'):
        raise ValueError('Only PPTX and PDF supported by this renderer.')
    if output.exists():
        raise ValueError(f'Use a fresh render directory to prevent stale evidence: {output}')
    if not 50<=dpi<=300:
        raise ValueError('DPI must be 50..300.')
    output.parent.mkdir(parents=True,exist_ok=True)
    office_version=None
    with tempfile.TemporaryDirectory(prefix='deck-render-',dir=output.parent) as tmp:
        tmp=Path(tmp); stage=tmp/'result';stage.mkdir()
        if source.suffix.lower()=='.pptx':
            office=office_executable()
            if not office:
                raise RuntimeError('LibreOffice not found. Configure a local renderer; no PDF was generated.')
            proc=subprocess.run([office,'--version'],capture_output=True,text=True,timeout=20)
            office_version=(proc.stdout or proc.stderr).strip()
            pdfdir=tmp/'pdf';pdfdir.mkdir()
            profile=(tmp/'lo-profile').as_uri()
            cmd=[office,f'-env:UserInstallation={profile}','--headless','--convert-to','pdf','--outdir',str(pdfdir),str(source)]
            proc=subprocess.run(cmd,capture_output=True,text=True,timeout=180)
            pdf=pdfdir/(source.stem+'.pdf')
            if proc.returncode!=0 or not pdf.is_file():
                raise RuntimeError(f'Office conversion failed: {(proc.stdout+proc.stderr)[-3000:]}')
        else:
            pdf=source
        shutil.copyfile(pdf,stage/'deck.pdf')
        pages=[]
        with fitz.open(pdf) as doc:
            if not len(doc):raise ValueError('PDF has no pages.')
            if len(doc)>500:raise ValueError('More than 500 pages; split or approve a larger render job.')
            for i,page in enumerate(doc,1):
                name=f'page-{i:03}.png'
                pix=page.get_pixmap(matrix=fitz.Matrix(dpi/72,dpi/72),alpha=False)
                pix.save(stage/name)
                pages.append({'physical_index':i,'path':name,'sha256':sha256(stage/name),'width':pix.width,'height':pix.height})
        thumb_w=320; gap=16; header=25; cols=min(4,len(pages));thumb_h=round(thumb_w*pages[0]['height']/pages[0]['width'])
        rows=(len(pages)+cols-1)//cols
        montage=Image.new('RGB',(gap+cols*(thumb_w+gap),gap+rows*(thumb_h+header+gap)),'white')
        draw=ImageDraw.Draw(montage)
        for i,entry in enumerate(pages):
            with Image.open(stage/entry['path']) as img:
                img=img.convert('RGB');img.thumbnail((thumb_w,thumb_h))
                x=gap+(i%cols)*(thumb_w+gap);y=gap+(i//cols)*(thumb_h+header+gap)
                draw.text((x,y+3),f"Slide {i+1}",fill='black')
                montage.paste(img,(x,y+header))
        montage.save(stage/'montage.jpg',quality=90)
        manifest={'artifact':str(source),'artifact_sha256':sha256(source),
                  'renderer':{'office':office_version,'pdf_engine':'PyMuPDF '+importlib.metadata.version('PyMuPDF'),'dpi':dpi,'platform':sys.platform},
                  'pdf':'deck.pdf','pdf_sha256':sha256(stage/'deck.pdf'),
                  'montage':'montage.jpg','montage_sha256':sha256(stage/'montage.jpg'),
                  'page_count':len(pages),'pages':pages,
                  'limitations':['Rendering does not establish visual correctness; inspect page images.',
                                'Font/environment parity with Microsoft PowerPoint is not guaranteed.']}
        write_json(stage/'render.json',manifest)
        stage.rename(output)
    return manifest


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input');p.add_argument('--out',required=True);p.add_argument('--dpi',type=int,default=120)
    a=p.parse_args();r=render(a.input,a.out,a.dpi);print(f"Rendered {r['page_count']} pages to {Path(a.out).resolve()}")


if __name__=='__main__':
    try:main()
    except Exception as e:
        print(f'ERROR: {e}',file=sys.stderr);raise SystemExit(2)
