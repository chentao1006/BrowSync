#!/usr/bin/env python3
"""Verify localized native screenshots and 12 self-hosted browser marks."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit
import re,runpy,struct,hashlib,subprocess

ROOT=Path(__file__).resolve().parents[1]
SHOTS=runpy.run_path(str(ROOT/'scripts/website-copy/site-screenshots.py'))
ICONS=runpy.run_path(str(ROOT/'scripts/website-copy/browser-icons.py'))
class Page(HTMLParser):
    def __init__(self,text):
        super().__init__();self.tags=[];self.feed(text)
    def handle_starttag(self,tag,attrs):self.tags.append((tag,dict(attrs)))
def jpeg_size(path):
    data=path.read_bytes()
    assert data[:2]==b'\xff\xd8',path
    i=2
    while i<len(data):
        if data[i]!=0xff: i+=1;continue
        i+=1
        while data[i]==0xff:i+=1
        marker=data[i];i+=1
        if marker in (0xd8,0xd9) or 0xd0<=marker<=0xd7:continue
        n=int.from_bytes(data[i:i+2],'big')
        if marker in (0xc0,0xc1,0xc2,0xc3):
            h,w=struct.unpack('>HH',data[i+3:i+7]);return w,h
        i+=n
    raise AssertionError(path)
locales=SHOTS['SLUGS']
images=[];pages=0
for lang in locales:
    for name in [f'{i:06d}.jpg' for i in range(1,9)]+['laptop-browsers.jpg','laptop-router.jpg','laptop-home.jpg']:
        p=ROOT/'screenshots'/lang/name
        assert jpeg_size(p)==((2600,1800) if name in ('laptop-browsers.jpg','laptop-router.jpg') else (1800,1540)),p
        images.append(p)
# Every localized screenshot differs; no accidentally duplicated English image.
assert len({hashlib.sha256(p.read_bytes()).digest() for p in images})==len(images)
for path in [ROOT/'index.html',*(ROOT/l/'index.html' for l in locales)]:
    lang='zh' if path.name=='index.html' and path.parent==ROOT else path.parent.name
    p=Page(path.read_text())
    shots=[a for tag,a in p.tags if tag=='img' and '/screenshots/' in a.get('src','')]
    assert len(shots)==8,path
    assert all(a['src'].startswith(f'/screenshots/{lang}/') for a in shots),path
    assert all(re.search(r'/00000[1-8]\.jpg\?',a['src']) for a in shots),path
    assert path.read_text().count('class="macbook-frame"')==1,path
    assert path.read_text().split('class="macbook-frame"',1)[1].index('id="carousel"') < path.read_text().split('class="macbook-frame"',1)[1].index('id="carousel-dots"'),path
    assert 'lightboxImg.src = link.href' in path.read_text()
    chips=[a for tag,a in p.tags if tag=='span' and 'data-browser' in a]
    assert {a['data-browser'] for a in chips}=={row[0] for row in ICONS['BROWSERS']} and len(chips)==12,path
    part=path.read_text().split('<div class="supported-browser-grid">',1)[1].split('</div>',1)[0]
    marks=[a for tag,a in Page(part).tags if tag=='img']
    assert len(marks)==12 and all(a['src'].startswith('/assets/browser-icons/') and (ROOT/urlsplit(a['src']).path.lstrip('/')).is_file() for a in marks),path
    assert re.search(r'data-browser="arc"[^<]*<img[^>]*> Arc</span>',part),path
    pages+=1
for path in [*(ROOT/'guides').rglob('index.html'), ROOT/'en/sync-safari-chrome-bookmarks/index.html']:
    # Determine the guide page language directly from its path.
    rel=path.relative_to(ROOT).parts
    lang=rel[1] if rel[0]=='guides' else rel[0]
    imgs=[a for t,a in Page(path.read_text()).tags if t=='img' and '/screenshots/' in a.get('src','')]
    for a in imgs:
        assert a['src'].startswith(f'/screenshots/{lang}/laptop-') and jpeg_size(ROOT/urlsplit(a['src']).path.lstrip('/'))==(2600,1800),path
        assert a['alt'] in (SHOTS['BROWSER_CAPTION'][lang],SHOTS['ROUTER_CAPTION'][lang]),path
    pages+=bool(imgs)
print(f'PASS: {len(images)} localized JPEGs; {pages} image pages; 12 brand marks per homepage; real localized captions and full-resolution zoom.')
