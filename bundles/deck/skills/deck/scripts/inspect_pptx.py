#!/usr/bin/env python3
"""Inventory slide IDs, shapes, native text, notes and media without executing content.
Not a visual quality checker; text stored in pictures is not OCRed.
"""
from __future__ import annotations
import argparse
import hashlib
from pathlib import Path
import posixpath
import re
import sys
import xml.etree.ElementTree as ET
from zipfile import ZipFile
from common import sha256, write_json

NS = {'p':'http://schemas.openxmlformats.org/presentationml/2006/main',
      'a':'http://schemas.openxmlformats.org/drawingml/2006/main',
      'r':'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}
REL_NS = 'http://schemas.openxmlformats.org/package/2006/relationships'


def xml(archive, name):
    raw = archive.read(name)
    if b'<!DOCTYPE' in raw.upper() or b'<!ENTITY' in raw.upper():
        raise ValueError(f'External/entity-bearing XML not accepted: {name}')
    return ET.fromstring(raw)


def rels(archive, part):
    folder, base = posixpath.split(part)
    name = posixpath.join(folder, '_rels', base + '.rels')
    if name not in archive.namelist():
        return {}
    result = {}
    for r in xml(archive, name):
        external = r.attrib.get('TargetMode') == 'External'
        target = r.attrib['Target']
        resolved = target if external else posixpath.normpath(posixpath.join(folder, target))
        if not external and resolved.startswith('/'):
            resolved = resolved.lstrip('/')
        result[r.attrib['Id']] = {'target': resolved, 'type':r.attrib.get('Type',''), 'external':external}
    return result


def get_inventory(filename):
    filename = Path(filename).resolve()
    with ZipFile(filename) as z:
        if sum(i.file_size for i in z.infolist()) > 2_000_000_000:
            raise ValueError('Expanded package exceeds inspection safety limit (2 GB).')
        pres = xml(z, 'ppt/presentation.xml')
        size = pres.find('p:sldSz', NS)
        width, height = int(size.get('cx')), int(size.get('cy'))
        p_rels = rels(z, 'ppt/presentation.xml')
        result = {'artifact': str(filename), 'artifact_sha256': sha256(filename),
                  'size_emu': [width,height], 'size_inch': [width/914400,height/914400],
                  'slides':[], 'fonts':[], 'warnings':['Text in raster/vector images is not inspected; render and view those images.']}
        font_names = set()
        for n, item in enumerate(pres.findall('p:sldIdLst/p:sldId', NS), 1):
            native = item.get('id')
            part = p_rels[item.get('{'+NS['r']+'}id')]['target']
            tree = xml(z, part)
            rmap = rels(z, part)
            shapes = []
            printed = []
            for shape in tree.findall('.//p:spTree/*', NS):
                # Grouped child content is represented in its parent; no false absolute-coordinate assertions.
                cnp = shape.find('.//p:cNvPr', NS)
                text = '\n'.join(''.join(t.text or '' for t in para.findall('.//a:t', NS)) for para in shape.findall('.//a:p', NS))
                record = {'shape_id': cnp.get('id') if cnp is not None else None,
                          'name': cnp.get('name') if cnp is not None else None,
                          'kind':shape.tag.rsplit('}',1)[-1], 'text':text}
                xfrm = shape.find('.//a:xfrm', NS)
                if xfrm is not None:
                    off, ext = xfrm.find('a:off', NS), xfrm.find('a:ext', NS)
                    if off is not None and ext is not None:
                        rect = [int(off.get('x')),int(off.get('y')),int(ext.get('cx')),int(ext.get('cy'))]
                        record['rect_emu'] = rect
                        record['outside_canvas'] = rect[0] < -1000 or rect[1] < -1000 or rect[0]+rect[2] > width+1000 or rect[1]+rect[3] > height+1000
                        if rect[1] > height * .86 and re.fullmatch(r'\d{1,3}', text.strip()):
                            printed.append(text.strip())
                sizes = sorted({int(x.get('sz'))/100 for x in shape.findall('.//a:rPr',NS) if x.get('sz')})
                if sizes:
                    record['explicit_font_sizes_pt'] = sizes
                images=[]
                for blip in shape.findall('.//a:blip',NS):
                    rid=blip.get('{'+NS['r']+'}embed')
                    if rid and rid in rmap and not rmap[rid]['external']:
                        imagepart=rmap[rid]['target']
                        if imagepart in z.namelist():
                            images.append({'part':imagepart,'sha256':hashlib.sha256(z.read(imagepart)).hexdigest()})
                if images:
                    record['images']=images
                if cnp is not None or text or images:
                    shapes.append(record)
            for font in tree.findall('.//a:latin',NS)+tree.findall('.//a:ea',NS)+tree.findall('.//a:cs',NS):
                if font.get('typeface'):
                    font_names.add(font.get('typeface'))
            notes=[]
            for rel in rmap.values():
                if rel['type'].endswith('/notesSlide') and not rel['external']:
                    nt=xml(z, rel['target'])
                    notes.append('\n'.join(x.text or '' for x in nt.findall('.//a:t',NS)))
            visible_text=[s['text'] for s in shapes if s['text'].strip()]
            result['slides'].append({'id':f'pptx-{native}', 'native_slide_id':native,'physical_index':n,
                                     'printed_label_candidates':printed, 'part':part,
                                     'hidden':tree.get('show')=='0',
                                     'title_candidate':visible_text[0][:200] if visible_text else '',
                                     'shapes':shapes,'notes':notes,
                                     'external_relationships':[r for r in rmap.values() if r['external']]})
        result['fonts']=sorted(font_names)
        result['slide_count']=len(result['slides'])
        if any('vbaProject' in n for n in z.namelist()):
            result['warnings'].append('Macro payload present; never execute it.')
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('input')
    p.add_argument('--out',required=True)
    args=p.parse_args()
    if Path(args.input).resolve()==Path(args.out).resolve():
        raise ValueError('Output must differ from input.')
    result=get_inventory(args.input)
    write_json(args.out,result)
    print(f"{result['slide_count']} slides; inventory: {args.out}")


if __name__=='__main__':
    try:
        main()
    except Exception as exc:
        print(f'ERROR: {exc}',file=sys.stderr)
        raise SystemExit(2)
